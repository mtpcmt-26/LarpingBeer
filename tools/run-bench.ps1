# SPDX-License-Identifier: MIT
# Run on a GitHub-hosted Windows runner, using the same compiled workloads for both revisions.
param([Parameter(Mandatory)][ValidateSet('suspect','larpingbeer')][string]$Label)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
if ($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_ENVIRONMENT -ne 'github-hosted' -or !$env:RUNNER_TEMP) {
    throw 'Benchmarks require a GitHub-hosted runner'
}
$root = Split-Path -Parent $PSScriptRoot
$out = Join-Path $root 'perf-results'
New-Item -ItemType Directory -Force $out | Out-Null
$metrics = @()
function Read-Benchmark([string]$Package, [string]$Test) {
    $lines = & cargo test --release --locked -p $Package --test $Test -- --ignored --nocapture --test-threads=1
    if ($LASTEXITCODE -ne 0) { throw "Benchmark failed for $Test" }
    $found = @()
    foreach ($line in $lines) {
        if ($line -match 'LB_BENCH (\{.*\})') {
            $found += ($Matches[1] | ConvertFrom-Json)
        }
    }
    if (!$found.Count) { throw "No measurements from $Test" }
    return $found
}
function Measure-Startup([string]$Exe) {
    $runs = @()
    for ($i = 0; $i -lt 14; $i++) {
        $info = [Diagnostics.ProcessStartInfo]::new()
        $info.FileName = $Exe
        $info.ArgumentList.Add('--help')
        $info.UseShellExecute = $false
        $info.RedirectStandardOutput = $true
        $info.RedirectStandardError = $true
        $watch = [Diagnostics.Stopwatch]::StartNew()
        $process = [Diagnostics.Process]::Start($info)
        try {
            $null = $process.Handle
            $stdout = $process.StandardOutput.ReadToEndAsync()
            $stderr = $process.StandardError.ReadToEndAsync()
            $peak = $null
            while (!$process.HasExited -and $watch.ElapsedMilliseconds -lt 30000) {
                try {
                    $observed = $process.PeakWorkingSet64
                    if ($null -eq $peak -or $observed -gt $peak) { $peak = $observed }
                } catch {}
                $null = $process.WaitForExit(1)
            }
            if (!$process.HasExited) {
                $process.Kill()
                throw 'CLI startup timed out'
            }
            $watch.Stop()
            $null = $stdout.GetAwaiter().GetResult()
            $err = $stderr.GetAwaiter().GetResult()
            if ($process.ExitCode -ne 0) { throw "CLI failed: $err" }
            $cpu = $null
            try { $cpu = $process.TotalProcessorTime.TotalMilliseconds } catch {}
            try { $peak = [Math]::Max([long]($peak ?? 0), $process.PeakWorkingSet64) } catch {}
            if ($i -ge 2) {
                $runs += [ordered]@{ elapsed_ms = $watch.Elapsed.TotalMilliseconds; cpu_ms = $cpu; peak_working_set_bytes = $peak }
            }
        } finally {
            $process.Dispose()
        }
    }
    return $runs
}
Push-Location (Join-Path $root 'vendor/suspect/engine')
try {
    $metrics += @(Read-Benchmark 'suspect-core' 'lb_flight')
    $metrics += @(Read-Benchmark 'suspect-settings-core' 'lb_pipeline')
    if ($metrics.Count -ne 7) { throw 'Expected seven workload measurements' }
    & cargo build --release --locked -p suspect --bin victory-suspect
    if ($LASTEXITCODE -ne 0) { throw 'CLI build failed' }
    $exe = Join-Path $env:CARGO_TARGET_DIR 'release/victory-suspect.exe'
    $startup = @(Measure-Startup $exe)
    $cpu = (Get-CimInstance Win32_Processor | Select-Object -First 1 -ExpandProperty Name)
    $os = (Get-CimInstance Win32_OperatingSystem | Select-Object -ExpandProperty Caption)
    $rust = (& rustc --version).Trim()
    $report = [ordered]@{
        schema = 1
        label = $Label
        upstream_revision = 'eb76851d91bfe86e76d40ff6b5d48f49f12894e4'
        repository_commit = $env:GITHUB_SHA
        runner = $env:RUNNER_OS
        cpu = $cpu
        os = $os
        rust = $rust
        workloads = $metrics
        cli_help_startup = $startup
    }
    $report | ConvertTo-Json -Depth 8 | Set-Content -Encoding utf8 (Join-Path $out "$Label.json")
    Write-Host ("LB_REPORT " + ($report | ConvertTo-Json -Depth 8 -Compress))
    Write-Host "Wrote $Label benchmark results"
} finally {
    Pop-Location
}
