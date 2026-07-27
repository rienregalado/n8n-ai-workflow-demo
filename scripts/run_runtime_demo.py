from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from scripts.common import ROOT, load_json, sha256_json, write_json

SCENARIOS = [
    ("accepted", ROOT / "fixtures/requests/accepted.json", 200, "accepted", "accepted-execution.json"),
    ("rejected_input", ROOT / "fixtures/requests/rejected.json", 400, "rejected_input", "rejected-input-execution.json"),
    ("rejected_service_response", ROOT / "fixtures/requests/invalid-service.json", 502, "rejected_service_response", "rejected-service-execution.json"),
]


def _post_json(url: str, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"content-type": "application/json", "accept": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            status = response.status
            body = response.read()
    except urllib.error.HTTPError as exc:
        status = exc.code
        body = exc.read()
    parsed = json.loads(body.decode("utf-8"))
    if not isinstance(parsed, dict):
        raise RuntimeError("workflow response must be a JSON object")
    return status, parsed


def _record(scenario: str, request_payload: dict[str, Any], status: int, response: dict[str, Any]) -> dict[str, Any]:
    evidence = response.get("evidence")
    if not isinstance(evidence, dict):
        raise RuntimeError(f"{scenario}: response omitted evidence")
    execution = evidence.get("execution")
    if not isinstance(execution, dict):
        raise RuntimeError(f"{scenario}: evidence omitted execution")
    record: dict[str, Any] = {
        "schema_version": "1.0",
        "capture_kind": "runtime",
        "scenario": scenario,
        "captured_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "http_status": status,
        "request": request_payload,
        "workflow_response": response,
        "execution": {
            "execution_id": str(execution.get("execution_id", "")),
            "workflow_id": str(execution.get("workflow_id", "")),
            "workflow_name": str(execution.get("workflow_name", "")),
            "execution_mode": str(execution.get("execution_mode", "")),
            "status": str(evidence.get("status", "")),
            "received_at": str(evidence.get("received_at", "")),
            "completed_at": str(evidence.get("completed_at", "")),
        },
        "trace_id": evidence.get("trace_id"),
        "source_refs": evidence.get("source_refs") if isinstance(evidence.get("source_refs"), list) else [],
        "response_fingerprint": evidence.get("response_fingerprint"),
        "synthetic": evidence.get("synthetic") is True,
        "read_only": evidence.get("read_only") is True,
    }
    record["evidence_fingerprint"] = sha256_json(record)
    return record


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:5678")
    parser.add_argument("--output-dir", default="evidence/runtime")
    args = parser.parse_args()
    webhook = args.base_url.rstrip("/") + "/webhook/synthetic-ai-evidence-v2"
    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    failures: list[str] = []
    for scenario, fixture_path, expected_http, expected_status, filename in SCENARIOS:
        payload = load_json(fixture_path)
        http_status, response = _post_json(webhook, payload)
        actual_status = response.get("evidence", {}).get("status") if isinstance(response.get("evidence"), dict) else None
        if http_status != expected_http:
            failures.append(f"{scenario}: expected HTTP {expected_http}, got {http_status}")
        if actual_status != expected_status:
            failures.append(f"{scenario}: expected status {expected_status}, got {actual_status}")
        record = _record(scenario, payload, http_status, response)
        write_json(output_dir / filename, record)
        print(f"captured {scenario}: HTTP {http_status}, execution {record['execution']['execution_id']}")

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
