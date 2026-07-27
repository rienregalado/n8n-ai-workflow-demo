[CmdletBinding()]
param(
    [string]$Version = "v1.1.0"
)

$ErrorActionPreference = "Stop"
$RepoRoot = (& git rev-parse --show-toplevel).Trim()
if (-not $RepoRoot) { throw "Unable to resolve Git repository root." }
Set-Location $RepoRoot

& "$RepoRoot\scripts\cleanup_local.ps1"
python -m scripts.generate_static_evidence
python -m scripts.validate_workflow --check-committed
python -m scripts.check_code_nodes --check-committed
python -m scripts.validate_evidence --require-runtime
python -m scripts.render_evidence_images
python -m scripts.generate_validation_report
python -m scripts.generate_manifest
python -m scripts.verify_manifest
python -m scripts.security_scan
python -m pytest -q

git diff --check
if (git status --porcelain | Select-String -Pattern '^\?\? \.env$') {
    throw ".env must not be committed."
}
Write-Host "Release candidate $Version validated. Review git status before committing."
git status --short
