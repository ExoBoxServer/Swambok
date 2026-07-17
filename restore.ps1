param(
    [Parameter(Mandatory=$true)][string]$BackupRoot,
    [string]$ProjectRoot = "P:\docker\ctg_scanner"
)

$ErrorActionPreference = "Stop"
$python = Join-Path $ProjectRoot "venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    throw "Python environment not found: $python"
}

Push-Location $ProjectRoot
try {
    & $python -m app restore $BackupRoot --target $ProjectRoot
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
