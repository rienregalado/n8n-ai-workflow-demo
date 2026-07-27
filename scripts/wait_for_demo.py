from __future__ import annotations

import argparse
import time
import urllib.error
import urllib.request


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:5678")
    parser.add_argument("--timeout", type=int, default=180)
    args = parser.parse_args()
    deadline = time.monotonic() + args.timeout
    health = args.base_url.rstrip("/") + "/healthz"
    webhook = args.base_url.rstrip("/") + "/webhook/synthetic-ai-evidence-v2"
    last_error = ""
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(health, timeout=3) as response:
                if response.status == 200:
                    request = urllib.request.Request(
                        webhook,
                        data=b'{"request_id":"readiness-probe","prompt":"ready","mode":"status","scenario":"accepted"}',
                        headers={"content-type": "application/json"},
                        method="POST",
                    )
                    with urllib.request.urlopen(request, timeout=10) as webhook_response:
                        if webhook_response.status == 200:
                            print("n8n health and synthetic webhook are ready")
                            return 0
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            last_error = str(exc)
        time.sleep(2)
    print(f"demo did not become ready within {args.timeout}s: {last_error}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
