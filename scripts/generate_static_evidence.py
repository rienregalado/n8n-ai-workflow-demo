from __future__ import annotations

from scripts.check_code_nodes import validate as validate_code
from scripts.common import ROOT, write_json
from scripts.validate_workflow import validate as validate_workflow


def main() -> int:
    workflow = validate_workflow()
    code = validate_code()
    write_json(ROOT / "evidence/static/workflow-validation.json", workflow)
    write_json(ROOT / "evidence/static/code-node-validation.json", code)
    return 0 if workflow["passed"] and code["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
