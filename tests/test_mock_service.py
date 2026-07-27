import hashlib

from mock_service.app import MAX_PROMPT_CHARS, build_response
from scripts.common import ROOT, load_json


def test_valid_mock_response_is_grounded_and_read_only() -> None:
    request = load_json(ROOT / "fixtures/requests/accepted.json")
    workflow = load_json(ROOT / "workflows/sanitized-ai-evidence-workflow.json")
    normalize = next(node for node in workflow["nodes"] if node["name"] == "Normalize and Validate Input")
    assert "src_ops_001" in normalize["parameters"]["jsCode"]
    request["source_refs"] = load_json(ROOT / "fixtures/responses/valid.json")["sources"]
    status, body = build_response(request, "trace-test")
    assert status == 200
    assert body["ok"] is True
    assert body["read_only"] is True
    assert body["synthetic"] is True
    assert len(body["response_fingerprint"]) == 64
    assert body["response_fingerprint"] == hashlib.sha256(body["output"].encode("utf-8")).hexdigest()
    assert {item["source_id"] for item in body["sources"]} == {"src_ops_001", "src_ops_002"}
    assert all(item["source_uri"].startswith("synthetic://") for item in body["sources"])


def test_invalid_service_scenario_is_deliberately_rejected_by_workflow_contract() -> None:
    request = load_json(ROOT / "fixtures/requests/invalid-service.json")
    request["source_refs"] = load_json(ROOT / "fixtures/responses/valid.json")["sources"]
    status, body = build_response(request, "trace-invalid")
    assert status == 200
    assert body["read_only"] is False
    assert body["response_fingerprint"] == "not-a-sha256"
    assert body["output"] == ""


def test_mock_service_enforces_prompt_bound() -> None:
    request = load_json(ROOT / "fixtures/requests/accepted.json")
    request["source_refs"] = load_json(ROOT / "fixtures/responses/valid.json")["sources"]
    request["prompt"] = "x" * (MAX_PROMPT_CHARS + 1)
    status, body = build_response(request, "trace-bound")
    assert status == 400
    assert body["ok"] is False
