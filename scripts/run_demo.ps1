[CmdletBinding()]
param(
    [switch]$KeepRunning
)

$ErrorActionPreference = "Stop"
$RepoRoot = (& git rev-parse --show-toplevel).Trim()
if (-not $RepoRoot) { throw "Unable to resolve Git repository root." }
Set-Location $RepoRoot

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
}

docker compose down -v --remove-orphans 2>$null
docker compose up --build -d
try {
    python -m scripts.wait_for_demo --timeout 180
    python -m scripts.run_runtime_demo --output-dir evidence/runtime
    python -m scripts.validate_evidence --require-runtime
    python -m scripts.render_evidence_images
    Write-Host "Runtime evidence captured under evidence/runtime and docs/images."
}
finally {
    if (-not $KeepRunning) {
        docker compose down -v --remove-orphans
    }
}
