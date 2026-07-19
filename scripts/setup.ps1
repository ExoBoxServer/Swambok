param([switch]$ResetDemo)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $projectRoot '.venv\Scripts\python.exe'

Set-Location -LiteralPath $projectRoot

if (-not (Test-Path -LiteralPath $venvPython)) {
    py -3.12 -m venv (Join-Path $projectRoot '.venv')
}

& $venvPython -m pip install --disable-pip-version-check -r (Join-Path $projectRoot 'requirements.txt')
& $venvPython -m swambok migrate
$seedArgs = @('-m', 'swambok', 'seed-demo')
if ($ResetDemo) { $seedArgs += '--reset' }
& $venvPython @seedArgs

Write-Output 'Swambok setup complete. Run scripts\run-demo.ps1 and open http://127.0.0.1:8092.'
