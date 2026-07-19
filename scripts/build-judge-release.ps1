param([string]$OutputDirectory = 'output')

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot

if (git status --porcelain) {
    throw 'The judge build must be created from a clean Git worktree.'
}

$outputRoot = [IO.Path]::GetFullPath((Join-Path $projectRoot $OutputDirectory))
$projectPrefix = [IO.Path]::GetFullPath($projectRoot).TrimEnd('\') + '\'
if (-not ($outputRoot.TrimEnd('\') + '\').StartsWith($projectPrefix, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'OutputDirectory must remain inside the Swambok project root.'
}

New-Item -ItemType Directory -Path $outputRoot -Force | Out-Null
$stagingRoot = Join-Path $outputRoot ".judge-build-$PID"
if (Test-Path -LiteralPath $stagingRoot) {
    throw "Temporary judge-build path already exists: $stagingRoot"
}

$packageRoot = Join-Path $stagingRoot 'swambok-build-week-judge-test-build'
$sourceArchive = Join-Path $stagingRoot 'source.zip'
$finalArchive = Join-Path $outputRoot 'swambok-build-week-judge-test-build.zip'
$archiveChecksum = Join-Path $outputRoot 'swambok-build-week-judge-test-build.zip.sha256'

try {
    New-Item -ItemType Directory -Path $packageRoot -Force | Out-Null
    git archive --format=zip --output=$sourceArchive HEAD
    if ($LASTEXITCODE -ne 0) { throw 'git archive failed.' }
    Expand-Archive -LiteralPath $sourceArchive -DestinationPath $packageRoot

    $manifest = Get-ChildItem -LiteralPath $packageRoot -Recurse -File |
        Sort-Object FullName |
        ForEach-Object {
            $relative = $_.FullName.Substring($packageRoot.TrimEnd('\').Length + 1).Replace('\', '/')
            $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLowerInvariant()
            "$hash  $relative"
        }
    Set-Content -LiteralPath (Join-Path $packageRoot 'JUDGE_BUILD_MANIFEST.sha256') -Value $manifest -Encoding ascii

    if (Test-Path -LiteralPath $finalArchive) { Remove-Item -LiteralPath $finalArchive -Force }
    Compress-Archive -Path (Join-Path $packageRoot '*') -DestinationPath $finalArchive -CompressionLevel Optimal
    $finalHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $finalArchive).Hash.ToLowerInvariant()
    Set-Content -LiteralPath $archiveChecksum -Value "$finalHash  swambok-build-week-judge-test-build.zip" -Encoding ascii

    [pscustomobject]@{
        commit = (git rev-parse HEAD).Trim()
        archive = $finalArchive
        sha256 = $finalHash
        files = @($manifest).Count + 1
    } | ConvertTo-Json
}
finally {
    $resolvedStaging = [IO.Path]::GetFullPath($stagingRoot)
    if ($resolvedStaging.StartsWith($outputRoot.TrimEnd('\') + '\', [StringComparison]::OrdinalIgnoreCase) -and
        (Test-Path -LiteralPath $resolvedStaging)) {
        Remove-Item -LiteralPath $resolvedStaging -Recurse -Force
    }
}
