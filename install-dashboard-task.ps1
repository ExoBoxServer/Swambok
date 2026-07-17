param(
    [string]$ProjectRoot = "P:\docker\ctg_scanner"
)

$ErrorActionPreference = "Stop"
$runtime = Join-Path $ProjectRoot "scripts\ctg-runtime.ps1"
if (-not (Test-Path -LiteralPath $runtime)) {
    throw "Dashboard runtime controller not found: $runtime"
}

& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $runtime install-dashboard-task -ProjectRoot $ProjectRoot
exit $LASTEXITCODE
