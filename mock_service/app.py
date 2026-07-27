from __future__ import annotations

import hashlib
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

MAX_REQUEST_BYTES = 65_536
MAX_PROMPT_CHARS = 4_000
MAX_SOURCE_REFS = 8
SHA256_RE = re.compile(r"^[a-f0-9]{64}$")


def _valid_source_refs(value: Any) -> list[dict[str, str]]:
    if not isinstance(value, list):
        return []
    refs: list[dict[str, str]] = []
    for item in value[:MAX_SOURCE_REFS]:
        if not isinstance(item, dict):
            continue
        source_id = str(item.get("source_id", "")).strip()[:120]
        revision = str(item.get("source_revision", "")).strip()[:120]
        content_hash = str(item.get("content_hash", "")).strip().lower()
        source_uri = str(item.get("source_uri", "")).strip()[:300]
        if (
            source_id
            and revision
            and SHA256_RE.fullmatch(content_hash)
            and source_uri.startswith("synthetic://")
            and all(existing["source_id"] != source_id for existing in refs)
        ):
            refs.append(
                {
                    "source_id": source_id,
                    "source_revision": revision,
                    "content_hash": content_hash,
                    "source_uri": source_uri,
                }
            )
    return refs


def build_response(payload: dict[str, Any], trace_id: str) -> tuple[int, dict[str, Any]]:
    prompt = str(payload.get("prompt", "")).strip()
    source_refs = _valid_source_refs(payload.get("source_refs"))
    scenario = str(payload.get("scenario", "accepted")).strip().lower()

    if not prompt or len(prompt) > MAX_PROMPT_CHARS or not source_refs:
        return 400, {
            "ok": False,
            "error": "bounded prompt and source_refs are required",
            "trace_id": trace_id,
            "read_only": True,
            "synthetic": True,
        }

    if scenario == "invalid_service_response":
        return 200, {
            "ok": True,
            "output": "",
            "model": "synthetic-rule-model-v2",
            "sources": [{"source_id": "unexpected-source"}],
            "response_fingerprint": "not-a-sha256",
            "trace_id": trace_id,
            "read_only": False,
            "synthetic": True,
        }

    if scenario != "accepted":
        return 400, {
            "ok": False,
            "error": "unsupported synthetic scenario",
            "trace_id": trace_id,
            "read_only": True,
            "synthetic": True,
        }

    output = (
        "The synthetic readiness evidence is grounded in src_ops_001 and "
        "src_ops_002. The result is bounded, read-only, and must be reviewed "
        "with the returned trace, revisions, and content hashes."
    )
    fingerprint = hashlib.sha256(output.encode("utf-8")).hexdigest()
    return 200, {
        "ok": True,
        "output": output,
        "model": "synthetic-rule-model-v2",
        "sources": source_refs,
        "response_fingerprint": fingerprint,
        "trace_id": trace_id,
        "read_only": True,
        "synthetic": True,
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "SyntheticMockAI/2.0"

    def _send(self, status: int, body: dict[str, Any]) -> None:
        encoded = json.dumps(body, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("cache-control", "no-store")
        self.send_header("x-content-type-options", "nosniff")
        self.send_header("content-length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/healthz":
            self._send(
                200,
                {
                    "ok": True,
                    "service": "synthetic-mock-ai",
                    "version": "2.0.0",
                    "read_only": True,
                },
            )
        else:
            self._send(404, {"ok": False, "error": "not found"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/v1/assist":
            self._send(404, {"ok": False, "error": "not found"})
            return

        content_type = str(self.headers.get("content-type", "")).split(";", 1)[0].strip().lower()
        if content_type != "application/json":
            self._send(415, {"ok": False, "error": "application/json required", "read_only": True, "synthetic": True})
            return

        try:
            declared_length = int(self.headers.get("content-length", "0"))
        except ValueError:
            declared_length = 0
        if declared_length < 1 or declared_length > MAX_REQUEST_BYTES:
            self._send(
                413,
                {
                    "ok": False,
                    "error": "request body exceeds public demo bound",
                    "read_only": True,
                    "synthetic": True,
                },
            )
            return

        try:
            payload = json.loads(self.rfile.read(declared_length))
        except (ValueError, json.JSONDecodeError):
            self._send(
                400,
                {
                    "ok": False,
                    "error": "invalid JSON",
                    "read_only": True,
                    "synthetic": True,
                },
            )
            return
        if not isinstance(payload, dict):
            self._send(400, {"ok": False, "error": "JSON object required"})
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
