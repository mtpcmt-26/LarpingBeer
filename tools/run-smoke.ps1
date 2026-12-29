# SPDX-License-Identifier: MIT
# Runs only on an ephemeral GitHub-hosted Windows runner.
$ErrorActionPreference = 'Stop'
if ($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_ENVIRONMENT -ne 'github-hosted') {
    throw 'This diagnostic script requires a GitHub-hosted runner.'
}
$deps = Join-Path $env:RUNNER_TEMP 'lb-smoke-deps'
npm install --prefix $deps --no-save --ignore-scripts playwright-core@1.55.0
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
$env:LB_SMOKE_ARTIFACTS = Join-Path $env:RUNNER_TEMP 'lb-ui-evidence'
$env:LB_PLAYWRIGHT = Join-Path $deps 'node_modules/playwright-core'
$env:LARPINGBEER_HOME = Join-Path $env:RUNNER_TEMP 'lb-smoke-home'
$env:WEBVIEW2_USER_DATA_FOLDER = Join-Path $env:RUNNER_TEMP 'lb-webview'
$env:WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS = '--remote-debugging-port=9222'
New-Item -ItemType Directory -Force $env:LARPINGBEER_HOME | Out-Null
$env:LB_SMOKE_GAME = Join-Path $env:RUNNER_TEMP 'lb-synthetic-game'
New-Item -ItemType Directory -Force $env:LB_SMOKE_GAME | Out-Null
[IO.File]::WriteAllBytes((Join-Path $env:LB_SMOKE_GAME 'game_scarlett_master.exe'), [byte[]]@(0, 1, 2, 3))
# Elevated WebView2 hosts ignore user-scoped environment overrides. Scope
# the machine policy to this application's identity on the disposable runner.
$policy = 'HKLM:\SOFTWARE\Policies\Microsoft\Edge\WebView2\AdditionalBrowserArguments'
$names = @('com.larpingbeer.launcher', 'LarpingBeer-Launcher.exe')
$process = $null
try {
    if (!(Test-Path $policy)) { New-Item -Path $policy -Force | Out-Null }
    foreach ($name in $names) {
        New-ItemProperty -Path $policy -Name $name -PropertyType String -Value '--remote-debugging-port=9222' -Force | Out-Null
    }
    $stdout = Join-Path $env:RUNNER_TEMP 'lb-stdout.log'
    $stderr = Join-Path $env:RUNNER_TEMP 'lb-stderr.log'
    $exe = (Resolve-Path ./app/LarpingBeer-Launcher.exe).Path
    $process = Start-Process -FilePath $exe -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
    node tools/smoke.cjs
    if ($LASTEXITCODE -ne 0) { throw 'Launcher smoke test failed' }
} finally {
    if ($null -ne $process) {
        $process.Refresh()
        if ($process.HasExited) { Write-Host "Launcher exit code $($process.ExitCode)" }
        else {
            Write-Host "Launcher window handle $($process.MainWindowHandle)"
            Stop-Process -Id $process.Id -Force
        }
    }
    Get-Process msedgewebview2 -ErrorAction SilentlyContinue | Select-Object Id, SessionId, Path | Format-Table | Out-Host
    foreach ($log in @($stdout, $stderr)) {
        if ($log -and (Test-Path $log)) { Get-Content $log -Tail 80 | Out-Host }
    }
    if (Test-Path $policy) {
        foreach ($name in $names) {
            Remove-ItemProperty -Path $policy -Name $name -ErrorAction SilentlyContinue
        }
    }
}
