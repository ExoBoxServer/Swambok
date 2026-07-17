param([int]$Port = 8092)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $projectRoot '.venv\Scripts\python.exe'

if (-not (Test-Path -LiteralPath $venvPython)) {
    throw 'The local virtual environment is missing. Run scripts\setup.ps1 first.'
}

$listener = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
if ($listener) {
    throw "Port $Port is already in use. Choose another port with -Port."
}

$env:SWAMBOK_DEMO_MODE = 'true'
$env:SWAMBOK_HOST = '127.0.0.1'
$env:SWAMBOK_PORT = [string]$Port
Set-Location -LiteralPath $projectRoot
Write-Output "Starting Swambok at http://127.0.0.1:$Port. Press Ctrl+C for a clean shutdown."
& $venvPython -m swambok serve --host 127.0.0.1 --port $Port
