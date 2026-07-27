from __future__ import annotations

import hashlib
import json
from pathlib import Path

from scripts.common import ROOT

EXCLUDED_PARTS = {".git", ".venv", "__pycache__", ".pytest_cache", "build", "dist"}
EXCLUDED_NAMES = {"MANIFEST.sha256", ".env", "failed-ci-log.txt"}


def included(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    if path.name in EXCLUDED_NAMES:
        return False
    if any(part in EXCLUDED_PARTS or part.endswith(".egg-info") for part in relative.parts):
        return False
    return path.is_file()


def main() -> int:
    manifest = ROOT / "MANIFEST.sha256"
    errors: list[str] = []
    checked = 0
    if not manifest.exists():
        print(json.dumps({"passed": False, "errors": ["MANIFEST.sha256 is missing"]}, indent=2))
        return 1
    listed: set[str] = set()
    for line_number, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            expected, relative = line.split("  ", 1)
        except ValueError:
            errors.append(f"line {line_number}: invalid manifest format")
            continue
        listed.add(relative)
        path = ROOT / relative
        if not path.is_file():
            errors.append(f"missing: {relative}")
            continue
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            errors.append(f"hash mismatch: {relative}")
        checked += 1
    current = {path.relative_to(ROOT).as_posix() for path in ROOT.rglob("*") if included(path)}
    for extra in sorted(current - listed):
        errors.append(f"unlisted: {extra}")
    result = {"passed": not errors, "checked": checked, "listed": len(listed), "current": len(current), "errors": errors}
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
