# SPDX-License-Identifier: MIT
# Create an unsigned, source-built development package on a hosted runner.
# This deliberately excludes third-party runtime binaries.
param(
    [Parameter(Mandatory)][string]$Artifact,
    [Parameter(Mandatory)][string]$Output,
    [Parameter(Mandatory)][string]$SourceRoot
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
if ($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_ENVIRONMENT -ne 'github-hosted' -or !$env:RUNNER_TEMP -or !$env:GITHUB_SHA) {
    throw 'Packaging requires a GitHub-hosted runner'
}
$exe = Join-Path $Artifact 'suspect-classic.exe'
$infoPath = Join-Path $Artifact 'build-info.json'
$info = Get-Content -LiteralPath $infoPath -Raw | ConvertFrom-Json
if ($info.project -ne 'victory-suspect' -or $info.sha256 -notmatch '^[0-9a-fA-F]{64}$') {
    throw 'Unexpected build information'
}
$sha = (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash
if ($sha -ne $info.sha256) { throw 'Built executable hash does not match' }
$stage = Join-Path $env:RUNNER_TEMP ('lb-classic-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $stage | Out-Null
Copy-Item -LiteralPath $exe, $infoPath -Destination $stage
Copy-Item -LiteralPath (Join-Path $SourceRoot 'engine/LICENSE'), (Join-Path $SourceRoot 'engine/NOTICE.md') -Destination $stage
$source = @(
    'LarpingBeer unsigned development build'
    ('Corresponding source https://github.com/mtpcmt-26/LarpingBeer/tree/' + $env:GITHUB_SHA)
    'The pinned Suspect submodule and preparation script are required.'
    'Third-party runtime binaries are not included.'
)
[IO.File]::WriteAllLines((Join-Path $stage 'SOURCE.txt'), $source)
$zip = Join-Path $Output 'LarpingBeer-Classic-dev.zip'
if (Test-Path -LiteralPath $zip) { throw 'Package output already exists' }
$files = @(Get-ChildItem -LiteralPath $stage -File | Select-Object -ExpandProperty FullName)
Compress-Archive -LiteralPath $files -DestinationPath $zip
if (!(Test-Path -LiteralPath $zip -PathType Leaf)) { throw 'Package was not created' }
Write-Host ('Package SHA256 ' + (Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash)
