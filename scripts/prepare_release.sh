#!/usr/bin/env sh
set -eu
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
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
git status --short
