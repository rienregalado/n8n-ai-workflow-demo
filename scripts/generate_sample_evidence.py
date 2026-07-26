from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from mock_service.app import build_response
from scripts.validate_workflow import validate


def main() -> int:
    output = Path("evidence/generated")
    output.mkdir(parents=True, exist_ok=True)
    request = {
        "request_id": "demo-evidence-001",
        "mode": "status",
        "prompt": "Report the synthetic readiness evidence",
        "read_only": True,
        "synthetic": True,
        "evidence": [
            {"source_id": "src_ops_001", "revision": "rev-3"},
            {"source_id": "src_ops_002", "revision": "rev-5"},
        ],
    }
    status, response = build_response(request, request["request_id"])
    workflow_errors = validate()
    record = {
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "request": request,
        "service_status": status,
        "service_response": response,
        "workflow_validation": {"passed": not workflow_errors, "errors": workflow_errors},
        "evidence_fingerprint": hashlib.sha256(json.dumps(response, sort_keys=True).encode()).hexdigest(),
    }
    path = output / "sample-workflow-evidence.json"
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(path)
    return 0 if status == 200 and not workflow_errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
