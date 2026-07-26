from __future__ import annotations

import hashlib
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any


def build_response(payload: dict[str, Any], trace_id: str) -> tuple[int, dict[str, Any]]:
    prompt = str(payload.get("prompt", "")).strip()
    evidence = payload.get("evidence")
    if not prompt or not isinstance(evidence, list):
        return 400, {"ok": False, "error": "prompt and evidence are required", "trace_id": trace_id, "read_only": True}
    source_ids = [str(item.get("source_id")) for item in evidence if isinstance(item, dict) and item.get("source_id")]
    output = (
        "The synthetic readiness evidence is available from src_ops_001. "
        "This response is read-only, does not mutate a source, and should be "
        "reviewed with its trace and evidence record."
    )
    fingerprint = hashlib.sha256(output.encode("utf-8")).hexdigest()
    return 200, {
        "ok": True,
        "output": output,
        "model": "synthetic-rule-model-v1",
        "sources": source_ids,
        "response_fingerprint": fingerprint,
        "trace_id": trace_id,
        "read_only": True,
        "synthetic": True,
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "SyntheticMockAI/1.0"

    def _send(self, status: int, body: dict[str, Any]) -> None:
        encoded = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/healthz":
            self._send(200, {"ok": True, "service": "synthetic-mock-ai", "version": "1.0.0"})
        else:
            self._send(404, {"ok": False, "error": "not found"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/v1/assist":
            self._send(404, {"ok": False, "error": "not found"})
            return
        try:
            length = min(int(self.headers.get("content-length", "0")), 65536)
            payload = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            self._send(400, {"ok": False, "error": "invalid JSON", "read_only": True})
            return
        trace_id = str(self.headers.get("X-Trace-ID", "synthetic-trace"))[:160]
        status, body = build_response(payload, trace_id)
        self._send(status, body)

    def log_message(self, format: str, *args: object) -> None:
        return


def main() -> None:
    server = ThreadingHTTPServer(("0.0.0.0", 8081), Handler)
    server.serve_forever()


if __name__ == "__main__":
    main()
