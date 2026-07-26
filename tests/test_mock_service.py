from mock_service.app import build_response


def test_mock_service_returns_grounded_read_only_response():
    status, body = build_response(
        {
            "prompt": "status",
            "evidence": [{"source_id": "src_ops_001", "revision": "rev-3"}],
        },
        "trace-001",
    )
    assert status == 200
    assert body["ok"] is True
    assert body["read_only"] is True
    assert body["sources"] == ["src_ops_001"]
    assert len(body["response_fingerprint"]) == 64


def test_mock_service_fails_closed_without_evidence():
    status, body = build_response({"prompt": "status"}, "trace-002")
    assert status == 400
    assert body["ok"] is False
