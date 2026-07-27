from __future__ import annotations

import argparse
import json
import subprocess
import sys

from scripts.check_code_nodes import validate as validate_code
from scripts.security_scan import scan
from scripts.validate_evidence import validate as validate_evidence
from scripts.validate_workflow import validate as validate_workflow


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-runtime", action="store_true")
    args = parser.parse_args()
    results = {
        "workflow": validate_workflow(),
        "code_nodes": validate_code(),
        "security": scan(),
        "evidence": validate_evidence(args.require_runtime),
    }
    pytest = subprocess.run([sys.executable, "-m", "pytest", "-q"], check=False)
    results["pytest"] = {"passed": pytest.returncode == 0, "returncode": pytest.returncode}
    manifest = subprocess.run([sys.executable, "-m", "scripts.verify_manifest"], check=False)
    results["manifest"] = {"passed": manifest.returncode == 0, "returncode": manifest.returncode}
    passed = all(bool(item.get("passed")) for item in results.values())
    print(json.dumps({"passed": passed, "results": results}, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
