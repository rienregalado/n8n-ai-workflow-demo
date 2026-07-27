from __future__ import annotations

import argparse
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.common import ROOT, load_json, sha256_json

RUNTIME_FILES = {
    "accepted": "accepted-execution.json",
    "rejected_input": "rejected-input-execution.json",
    "rejected_service_response": "rejected-service-execution.json",
}
EXAMPLE_FILES = {
    "accepted": "accepted-execution.example.json",
    "rejected_input": "rejected-input-execution.example.json",
    "rejected_service_response": "rejected-service-execution.example.json",
}


def _validate_record(path: Path, expected_scenario: str, require_runtime: bool) -> list[str]:
    errors: list[str] = []
    schema = load_json(ROOT / "schemas/execution-evidence.schema.json")
    record = load_json(path)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    for error in sorted(validator.iter_errors(record), key=lambda item: list(item.path)):
        errors.append(f"{path.relative_to(ROOT)}: {error.message}")
    if record.get("scenario") != expected_scenario:
        errors.append(f"{path.relative_to(ROOT)}: scenario mismatch")
    if require_runtime and record.get("capture_kind") != "runtime":
        errors.append(f"{path.relative_to(ROOT)}: runtime capture required")
    fingerprint = record.get("evidence_fingerprint")
    candidate = dict(record)
    candidate.pop("evidence_fingerprint", None)
    if fingerprint != sha256_json(candidate):
        errors.append(f"{path.relative_to(ROOT)}: evidence fingerprint mismatch")
    status_map = {"accepted": 200, "rejected_input": 400, "rejected_service_response": 502}
    if record.get("http_status") != status_map[expected_scenario]:
        errors.append(f"{path.relative_to(ROOT)}: HTTP status mismatch")
    if not record.get("synthetic") or not record.get("read_only"):
        errors.append(f"{path.relative_to(ROOT)}: synthetic/read_only boundary missing")
    trace_id = record.get("trace_id")
    if not isinstance(trace_id, str) or not trace_id.strip():
        errors.append(f"{path.relative_to(ROOT)}: trace ID is required")
    source_refs = record.get("source_refs", [])
    if expected_scenario in {"accepted", "rejected_service_response"} and len(source_refs) < 2:
        errors.append(f"{path.relative_to(ROOT)}: two source refs are required")
    if expected_scenario == "rejected_input" and source_refs:
        errors.append(f"{path.relative_to(ROOT)}: rejected input must not publish source refs")
    if expected_scenario == "accepted" and not isinstance(record.get("response_fingerprint"), str):
        errors.append(f"{path.relative_to(ROOT)}: accepted evidence requires a response fingerprint")
    execution = record.get("execution", {})
    if execution.get("status") != expected_scenario:
        errors.append(f"{path.relative_to(ROOT)}: execution terminal status mismatch")
    return errors


def validate(require_runtime: bool = False) -> dict[str, object]:
    directory = ROOT / ("evidence/runtime" if require_runtime else "evidence/examples")
    files = RUNTIME_FILES if require_runtime else EXAMPLE_FILES
    errors: list[str] = []
    for scenario, filename in files.items():
        path = directory / filename
        if not path.exists():
            errors.append(f"missing evidence file: {path.relative_to(ROOT)}")
            continue
        errors.extend(_validate_record(path, scenario, require_runtime))
    return {"passed": not errors, "require_runtime": require_runtime, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-runtime", action="store_true")
    args = parser.parse_args()
    result = validate(args.require_runtime)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
