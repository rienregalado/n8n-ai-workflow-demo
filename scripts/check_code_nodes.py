from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from scripts.common import ROOT, WORKFLOW_PATH, load_json, write_json


def validate(path: Path = WORKFLOW_PATH) -> dict[str, Any]:
    workflow = load_json(path)
    code_nodes = [node for node in workflow.get("nodes", []) if node.get("type") == "n8n-nodes-base.code"]
    failures: list[dict[str, str]] = []
    node_binary = shutil.which("node")
    if not node_binary:
        failures.append({"node": "<environment>", "error": "node executable not found"})
    else:
        for node in code_nodes:
            source = str(node.get("parameters", {}).get("jsCode", ""))
            if "${{" in source:
                failures.append({"node": str(node.get("name", "unknown")), "error": "invalid double-brace JavaScript template interpolation"})
                continue
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as handle:
                handle.write(source)
                temp_path = Path(handle.name)
            try:
                completed = subprocess.run(
                    [node_binary, "--check", str(temp_path)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if completed.returncode != 0:
                    failures.append(
                        {
                            "node": str(node.get("name", "unknown")),
                            "error": (completed.stderr or completed.stdout).strip()[:2000],
                        }
                    )
            finally:
                temp_path.unlink(missing_ok=True)
    return {
        "schema_version": "1.0",
        "validator": "code-node-javascript",
        "passed": not failures,
        "checks": {
            "code_node_count": len(code_nodes),
            "node_executable_found": bool(node_binary),
            "checked_nodes": [str(node.get("name", "unknown")) for node in code_nodes],
        },
        "errors": [f"{item['node']}: {item['error']}" for item in failures],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="evidence/static/code-node-validation.json")
    parser.add_argument("--check-committed", action="store_true")
    args = parser.parse_args()
    result = validate()
    output = ROOT / args.output
    if args.check_committed:
        committed = load_json(output)
        if committed != result:
            print(json.dumps({"passed": False, "error": "committed Code-node evidence is stale", "expected": result}, indent=2))
            return 1
    else:
        write_json(output, result)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
