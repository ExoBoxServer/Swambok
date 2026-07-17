param(
    [string]$ProjectRoot = "P:\docker\ctg_scanner",
    [string]$Destination = ""
)

$ErrorActionPreference = "Stop"
$python = Join-Path $ProjectRoot "venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    throw "Python environment not found: $python"
}

Push-Location $ProjectRoot
try {
    if ($Destination) {
        & $python -m app backup --destination $Destination
    } else {
        & $python -m app backup
    }
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
