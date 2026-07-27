from __future__ import annotations

import http.client
import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from mock_service.app import Handler, MAX_REQUEST_BYTES
from scripts.common import ROOT, load_json


def _request(url: str, body: bytes, content_type: str = "application/json") -> tuple[int, dict[str, object]]:
    request = urllib.request.Request(
        url,
        data=body,
        headers={"content-type": content_type, "X-Trace-ID": "http-test"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


def _request_with_declared_oversize(host: str, port: int) -> tuple[int, dict[str, object]]:
    """Exercise the Content-Length guard without streaming an oversized body.

    Sending the full rejected body can cause Windows to reset the socket when the
    server answers before consuming the body. The contract under test is the
    declared-length rejection, not operating-system TCP teardown behavior.
    """
    connection = http.client.HTTPConnection(host, port, timeout=5)
    try:
        connection.putrequest("POST", "/v1/assist")
        connection.putheader("content-type", "application/json")
        connection.putheader("X-Trace-ID", "http-test")
        connection.putheader("content-length", str(MAX_REQUEST_BYTES + 1))
        connection.endheaders()
        response = connection.getresponse()
        return response.status, json.loads(response.read())
    finally:
        connection.close()


def test_mock_service_http_contract() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        request = load_json(ROOT / "fixtures/requests/accepted.json")
        request["source_refs"] = load_json(ROOT / "fixtures/responses/valid.json")["sources"]
        status, body = _request(base + "/v1/assist", json.dumps(request).encode())
        assert status == 200
        assert body["ok"] is True
        assert body["trace_id"] == "http-test"
        assert body["read_only"] is True

        status, body = _request(base + "/v1/assist", b"not-json")
        assert status == 400
        assert body["ok"] is False

        status, body = _request(base + "/v1/assist", b"{}", "text/plain")
        assert status == 415
        assert body["ok"] is False

        status, body = _request_with_declared_oversize("127.0.0.1", server.server_port)
        assert status == 413
        assert body["ok"] is False
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
