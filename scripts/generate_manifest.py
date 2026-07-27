from __future__ import annotations

import hashlib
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
    lines = []
    for path in sorted(ROOT.rglob("*")):
        if not included(path):
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        relative = path.relative_to(ROOT).as_posix()
        lines.append(f"{digest}  {relative}")
    (ROOT / "MANIFEST.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {len(lines)} manifest entries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
