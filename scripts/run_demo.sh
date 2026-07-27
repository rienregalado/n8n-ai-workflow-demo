#!/usr/bin/env sh
set -eu

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

if [ ! -f .env ]; then
  cp .env.example .env
fi

docker compose down -v --remove-orphans >/dev/null 2>&1 || true
docker compose up --build -d
cleanup() {
  docker compose down -v --remove-orphans >/dev/null 2>&1 || true
}
trap cleanup EXIT INT TERM

python -m scripts.wait_for_demo --timeout 180
python -m scripts.run_runtime_demo --output-dir evidence/runtime
python -m scripts.validate_evidence --require-runtime
python -m scripts.render_evidence_images
printf '%s\n' 'Runtime evidence captured under evidence/runtime and docs/images.'
