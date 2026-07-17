param(
    [string]$ProjectRoot = (Split-Path -Parent $PSScriptRoot)
)

$ErrorActionPreference = 'Stop'
$outputPath = Join-Path $ProjectRoot 'docs\build-week\INITIAL_SOURCE_MANIFEST.json'
$excluded = '\\(\.git|venv|\.venv|__pycache__|\.pytest_cache|data|logs|reports|output|node_modules|build|dist)(\\|$)'

$files = Get-ChildItem -LiteralPath $ProjectRoot -File -Recurse -Force |
    Where-Object {
        $_.FullName -notmatch $excluded -and
        $_.FullName -ne $outputPath -and
        $_.FullName -notmatch '\\docs\\build-week\\' -and
        $_.Name -ne '.env'
    } |
    Sort-Object FullName |
    ForEach-Object {
        [ordered]@{
            path = $_.FullName.Substring($ProjectRoot.Length + 1).Replace('\\', '/')
            size = $_.Length
            sha256 = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        }
    }

$manifest = [ordered]@{
    schema_version = 1
    source = 'P:\docker\ctg_scanner'
    destination = 'Q:\Swambok'
    copied_at_local = '2026-07-17T16:47:42-05:00'
    file_count = @($files).Count
    files = @($files)
}

$json = $manifest | ConvertTo-Json -Depth 5
[System.IO.File]::WriteAllText($outputPath, $json + [Environment]::NewLine, [System.Text.UTF8Encoding]::new($false))
Write-Output "Wrote $outputPath with $(@($files).Count) files."
