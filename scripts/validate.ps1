$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $projectRoot '.venv\Scripts\python.exe'

if (-not (Test-Path -LiteralPath $venvPython)) {
    throw 'Run scripts\setup.ps1 first.'
}

Set-Location -LiteralPath $projectRoot
& $venvPython -m compileall -q swambok tests_swambok
& $venvPython -m pytest -q tests_swambok
& $venvPython -m swambok health
