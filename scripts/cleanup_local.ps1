[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$RepoRoot = (& git rev-parse --show-toplevel).Trim()
if (-not $RepoRoot) { throw "Unable to resolve Git repository root." }
Set-Location $RepoRoot

$FailedLog = Join-Path $RepoRoot "failed-ci-log.txt"
if (Test-Path $FailedLog) {
    Remove-Item -Force $FailedLog
    Write-Host "Removed $FailedLog"
}

$StrayReadme = Join-Path $HOME "README.md"
$RepoReadme = Join-Path $RepoRoot "README.md"
if ((Test-Path $StrayReadme) -and (Test-Path $RepoReadme)) {
    $StrayFirst = (Get-Content -LiteralPath $StrayReadme -TotalCount 1 -ErrorAction SilentlyContinue)
    if ($StrayFirst -eq "# n8n AI Workflow Demo") {
        Remove-Item -Force $StrayReadme
        Write-Host "Removed stray $StrayReadme"
    }
    else {
        Write-Warning "A home-directory README.md exists but does not match this project. It was not deleted: $StrayReadme"
    }
}

Get-ChildItem -Path $RepoRoot -Directory -Recurse -Force |
    Where-Object { $_.FullName -notlike "$RepoRoot\.git*" } |
    Where-Object { $_.Name -match '\.egg-info$|^build$|^dist$|^__pycache__$|^\.pytest_cache$' } |
    Sort-Object FullName -Descending |
    ForEach-Object {
        Remove-Item -Recurse -Force $_.FullName
        Write-Host "Removed $($_.FullName)"
    }

Write-Host "Local cleanup complete at $RepoRoot"
