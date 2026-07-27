from __future__ import annotations

import json
import re
from pathlib import Path

from scripts.common import ROOT

TEXT_SUFFIXES = {"", ".json", ".md", ".py", ".yml", ".yaml", ".toml", ".txt", ".sh", ".ps1", ".svg", ".example", ".dockerignore", ".gitignore", ".gitattributes"}
EXCLUDED_PARTS = {".git", ".venv", "__pycache__", ".pytest_cache", "build", "dist", "*.egg-info"}
PRIVATE_IPV4 = re.compile(r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b")
UUID_TENANT_CONTEXT = re.compile(r"(?i)(tenant|directory)[^\n]{0,40}\b[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\b")
SECRET_PATTERNS = [
    re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}"),
    re.compile(r"(?i)bearer\s+[A-Za-z0-9._~-]{20,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"(?i)(?:client_secret|api_key|access_token|password)\s*[:=]\s*['\"]?(?!replace|public-demo|example|placeholder)[^\s'\"]{12,}"),
]
PRIVATE_HOST_FRAGMENTS = (
    "rhserver-",
    "nt-svr-",
    "nt-mcp-",
    "nt-gtw-",
    "llm-worker-",
)


def scan() -> dict[str, object]:
    findings: list[str] = []
    scanned = 0
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT)
        if any(part in EXCLUDED_PARTS or part.endswith(".egg-info") for part in relative.parts):
            continue
        if path.name == "MANIFEST.sha256":
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in {"Dockerfile", "LICENSE"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        scanned += 1
        label = relative.as_posix()
        if PRIVATE_IPV4.search(text):
            findings.append(f"{label}: private IPv4 address")
        if UUID_TENANT_CONTEXT.search(text):
            findings.append(f"{label}: tenant/directory UUID context")
        lowered = text.lower()
        # The scanner necessarily contains the deny-list literals it enforces.
        # Do not mistake its own policy definitions for leaked infrastructure.
        if label != "scripts/security_scan.py":
            for fragment in PRIVATE_HOST_FRAGMENTS:
                if fragment in lowered:
                    findings.append(f"{label}: private hostname fragment {fragment}")
            for pattern in SECRET_PATTERNS:
                if pattern.search(text):
                    findings.append(f"{label}: possible secret pattern {pattern.pattern}")
    return {"passed": not findings, "scanned_files": scanned, "findings": findings}


def main() -> int:
    result = scan()
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
