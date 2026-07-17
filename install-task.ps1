param(
    [string]$ProjectRoot = "P:\docker\ctg_scanner"
)

$ErrorActionPreference = "Stop"
$runtime = Join-Path $ProjectRoot "scripts\ctg-runtime.ps1"
if (-not (Test-Path -LiteralPath $runtime)) {
    throw "Runtime controller not found: $runtime"
}

& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $runtime install-scanner-task -ProjectRoot $ProjectRoot
exit $LASTEXITCODE
