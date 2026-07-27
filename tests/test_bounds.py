from scripts.common import WORKFLOW_PATH, load_json


def test_request_and_response_bounds_are_explicit() -> None:
    workflow = load_json(WORKFLOW_PATH)
    serialized = str(workflow)
    assert "4000" in serialized
    assert "8000" in serialized
    assert "12000" in serialized
    assert "16000" in serialized
    http = next(node for node in workflow["nodes"] if node["type"] == "n8n-nodes-base.httpRequest")
    assert http["parameters"]["options"]["timeout"] == 10000
    assert http["maxTries"] == 2


def test_no_workflow_credentials_or_private_targets() -> None:
    workflow = load_json(WORKFLOW_PATH)
    serialized = str(workflow)
    assert "credentials" not in serialized
    assert "http://mock-ai:8081" in serialized
    assert "10." not in serialized
    assert "192.168." not in serialized
