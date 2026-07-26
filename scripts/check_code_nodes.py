from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

WORKFLOW = Path("workflows/sanitized-ai-evidence-workflow.json")


def main() -> int:
    node_binary = shutil.which("node")
    if not node_binary:
        print("node executable not found; JavaScript syntax gate cannot run")
        return 2
    workflow = json.loads(WORKFLOW.read_text(encoding="utf-8"))
    code_nodes = [node for node in workflow.get("nodes", []) if node.get("type") == "n8n-nodes-base.code"]
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="n8n-code-check-") as temp:
        for index, node in enumerate(code_nodes, start=1):
            path = Path(temp) / f"node-{index}.js"
            path.write_text(str(node.get("parameters", {}).get("jsCode", "")), encoding="utf-8")
            result = subprocess.run([node_binary, "--check", str(path)], text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if result.returncode != 0:
                failures.append(f"{node.get('name')}: {result.stdout.strip()}")
    if failures:
        print(json.dumps({"passed": False, "code_nodes": len(code_nodes), "failures": failures}, indent=2))
        return 1
    print(json.dumps({"passed": True, "code_nodes": len(code_nodes), "failures": []}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
