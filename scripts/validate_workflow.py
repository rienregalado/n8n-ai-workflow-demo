from __future__ import annotations

import json
import re
import sys
from pathlib import Path

WORKFLOW = Path("workflows/sanitized-ai-evidence-workflow.json")
PRIVATE_PATTERN = re.compile(r"(?:10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|172\.(?:1[6-9]|2\d|3[01])\.\d+\.\d+|\bnt-[a-z0-9-]+|nexarion|sharepoint\.com)", re.I)
SECRET_PATTERN = re.compile(r"(?:bearer\s+[A-Za-z0-9._-]{12,}|api[_-]?key\s*[:=]\s*[^<\s]+|password\s*[:=]\s*[^<\s]+)", re.I)


def validate(path: Path = WORKFLOW) -> list[str]:
    errors: list[str] = []
    raw = path.read_text(encoding="utf-8")
    data = json.loads(raw)
    nodes = data.get("nodes", [])
    names = [node.get("name") for node in nodes]
    ids = [node.get("id") for node in nodes]
    if data.get("active") is not False:
        errors.append("workflow must import inactive")
    if data.get("settings", {}).get("timezone") != "UTC":
        errors.append("workflow timezone must be UTC")
    if len(names) != len(set(names)):
        errors.append("node names must be unique")
    if len(ids) != len(set(ids)):
        errors.append("node IDs must be unique")
    if any("credentials" in node for node in nodes):
        errors.append("workflow must not contain credential references")
    if PRIVATE_PATTERN.search(raw):
        errors.append("private endpoint or hostname pattern found")
    if SECRET_PATTERN.search(raw):
        errors.append("secret-like value found")
    node_names = set(names)
    for source, groups in data.get("connections", {}).items():
        if source not in node_names:
            errors.append(f"connection source missing: {source}")
        for branch in groups.get("main", []):
            for target in branch:
                if target.get("node") not in node_names:
                    errors.append(f"connection target missing: {target.get('node')}")
    node_types = {node.get("type") for node in nodes}
    if "n8n-nodes-base.webhook" not in node_types:
        errors.append("webhook node missing")
    if sum(1 for node in nodes if node.get("type") == "n8n-nodes-base.respondToWebhook") < 3:
        errors.append("expected three terminal response nodes")
    http_nodes = [node for node in nodes if node.get("type") == "n8n-nodes-base.httpRequest"]
    if len(http_nodes) != 1:
        errors.append("expected exactly one HTTP Request node")
    else:
        node = http_nodes[0]
        if node.get("parameters", {}).get("method") != "POST":
            errors.append("mock service call must use POST")
        options = node.get("parameters", {}).get("options", {})
        timeout = int(options.get("timeout", 0))
        if not 1 <= timeout <= 30000:
            errors.append("HTTP timeout must be bounded")
        if not node.get("retryOnFail") or int(node.get("maxTries", 0)) > 3:
            errors.append("HTTP retry policy missing or excessive")
    forbidden_types = {"n8n-nodes-base.executeCommand", "n8n-nodes-base.postgres", "n8n-nodes-base.ssh"}
    present = sorted(forbidden_types & node_types)
    if present:
        errors.append(f"forbidden node types present: {present}")
    required_nodes = {
        "Normalize and Validate Input", "Validate Mock Service Response",
        "Build Accepted Evidence", "Build Service Failure Evidence",
        "Build Input Rejection Evidence",
    }
    missing = sorted(required_nodes - node_names)
    if missing:
        errors.append(f"required nodes missing: {missing}")
    return errors


def main() -> int:
    errors = validate()
    report = {"workflow": str(WORKFLOW), "passed": not errors, "errors": errors}
    print(json.dumps(report, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
