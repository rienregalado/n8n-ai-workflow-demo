from __future__ import annotations

import argparse
import json
import re
from collections import deque
from pathlib import Path
from typing import Any

from scripts.common import ROOT, WORKFLOW_PATH, load_json, write_json

PRIVATE_IPV4 = re.compile(r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b")
SECRET_KEYS = {"credentials", "authentication", "clientSecret", "accessToken", "apiKey"}
EXPECTED_TERMINALS = {
    "Respond 200 - Accepted",
    "Respond 400 - Invalid Input",
    "Respond 502 - Service Rejected",
}


def _reachable_terminals(start: str, connections: dict[str, Any], terminals: set[str]) -> set[str]:
    seen: set[str] = set()
    found: set[str] = set()
    queue: deque[str] = deque([start])
    while queue:
        current = queue.popleft()
        if current in seen:
            continue
        seen.add(current)
        if current in terminals:
            found.add(current)
            continue
        for outputs in connections.get(current, {}).get("main", []):
            for target in outputs or []:
                name = str(target.get("node", ""))
                if name:
                    queue.append(name)
    return found


def validate(path: Path = WORKFLOW_PATH) -> dict[str, Any]:
    workflow = load_json(path)
    nodes = workflow.get("nodes") if isinstance(workflow, dict) else None
    connections = workflow.get("connections") if isinstance(workflow, dict) else None
    errors: list[str] = []
    checks: dict[str, Any] = {}

    if not isinstance(nodes, list) or not nodes:
        errors.append("workflow nodes must be a non-empty array")
        nodes = []
    if not isinstance(connections, dict):
        errors.append("workflow connections must be an object")
        connections = {}

    names = [str(node.get("name", "")) for node in nodes]
    ids = [str(node.get("id", "")) for node in nodes]
    checks["node_count"] = len(nodes)
    checks["unique_node_names"] = len(names) == len(set(names)) and all(names)
    checks["unique_node_ids"] = len(ids) == len(set(ids)) and all(ids)
    if not checks["unique_node_names"]:
        errors.append("node names must be non-empty and unique")
    if not checks["unique_node_ids"]:
        errors.append("node IDs must be non-empty and unique")

    node_names = set(names)
    bad_targets: list[str] = []
    for source, channels in connections.items():
        if source not in node_names:
            bad_targets.append(f"unknown connection source: {source}")
        for outputs in channels.get("main", []):
            for target in outputs or []:
                target_name = str(target.get("node", ""))
                if target_name not in node_names:
                    bad_targets.append(f"unknown connection target: {target_name}")
    checks["connections_resolve"] = not bad_targets
    errors.extend(bad_targets)

    checks["inactive_on_import"] = workflow.get("active") is False
    if not checks["inactive_on_import"]:
        errors.append("workflow must remain inactive on import")

    serialized = json.dumps(workflow, sort_keys=True)
    checks["no_private_ipv4"] = PRIVATE_IPV4.search(serialized) is None
    if not checks["no_private_ipv4"]:
        errors.append("workflow contains a private IPv4 address")

    credential_findings = []
    for node in nodes:
        for key in SECRET_KEYS:
            value = node.get(key)
            if value not in (None, {}, [], "", False):
                credential_findings.append(f"{node.get('name')}: {key}")
    checks["no_credential_references"] = not credential_findings
    if credential_findings:
        errors.append("credential-bearing workflow fields found: " + ", ".join(credential_findings))

    webhooks = [node for node in nodes if node.get("type") == "n8n-nodes-base.webhook"]
    checks["single_bounded_webhook"] = len(webhooks) == 1 and webhooks[0].get("parameters", {}).get("path") == "synthetic-ai-evidence-v2"
    if not checks["single_bounded_webhook"]:
        errors.append("expected exactly one synthetic-ai-evidence-v2 webhook")

    http_nodes = [node for node in nodes if node.get("type") == "n8n-nodes-base.httpRequest"]
    checks["bounded_http_nodes"] = True
    for node in http_nodes:
        params = node.get("parameters", {})
        url = str(params.get("url", ""))
        timeout = int(params.get("options", {}).get("timeout", 0) or 0)
        if "DEMO_AI_SERVICE_URL" not in url or "mock-ai:8081" not in url:
            errors.append(f"{node.get('name')}: unsupported HTTP target")
            checks["bounded_http_nodes"] = False
        if timeout < 1 or timeout > 10_000:
            errors.append(f"{node.get('name')}: timeout must be 1..10000 ms")
            checks["bounded_http_nodes"] = False
        if int(node.get("maxTries", 1)) > 2:
            errors.append(f"{node.get('name')}: maxTries exceeds 2")
            checks["bounded_http_nodes"] = False

    response_expectations = {
        "Respond 200 - Accepted": 200,
        "Respond 400 - Invalid Input": 400,
        "Respond 502 - Service Rejected": 502,
    }
    checks["terminal_response_contracts"] = True
    by_name = {str(node.get("name", "")): node for node in nodes}
    for name, expected_code in response_expectations.items():
        node = by_name.get(name)
        options = node.get("parameters", {}).get("options", {}) if node else {}
        headers = options.get("responseHeaders", {}).get("entries", [])
        header_map = {str(item.get("name", "")).lower(): str(item.get("value", "")) for item in headers}
        if options.get("responseCode") != expected_code:
            errors.append(f"{name}: expected response code {expected_code}")
            checks["terminal_response_contracts"] = False
        if header_map.get("cache-control") != "no-store":
            errors.append(f"{name}: cache-control no-store is required")
            checks["terminal_response_contracts"] = False
        if header_map.get("x-content-type-options") != "nosniff":
            errors.append(f"{name}: x-content-type-options nosniff is required")
            checks["terminal_response_contracts"] = False

    checks["terminal_responses_present"] = EXPECTED_TERMINALS.issubset(node_names)
    if not checks["terminal_responses_present"]:
        errors.append("all accepted/rejected terminal responses are required")

    start = webhooks[0].get("name", "") if webhooks else ""
    reached = _reachable_terminals(start, connections, EXPECTED_TERMINALS) if start else set()
    checks["all_terminal_branches_reachable"] = reached == EXPECTED_TERMINALS
    if not checks["all_terminal_branches_reachable"]:
        errors.append(f"terminal reachability mismatch: {sorted(reached)}")

    required_tokens = [
        "execution_id",
        "source_revision",
        "content_hash",
        "response_fingerprint",
        "read_only",
        "synthetic",
        "prompt exceeds 4000 characters",
    ]
    missing_tokens = [token for token in required_tokens if token not in serialized]
    checks["evidence_contract_tokens"] = not missing_tokens
    if missing_tokens:
        errors.append("workflow evidence contract is missing: " + ", ".join(missing_tokens))

    return {
        "schema_version": "1.0",
        "validator": "workflow-static",
        "workflow": str(path.relative_to(ROOT)).replace("\\", "/"),
        "passed": not errors,
        "checks": checks,
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="evidence/static/workflow-validation.json")
    parser.add_argument("--check-committed", action="store_true")
    args = parser.parse_args()
    result = validate()
    output = ROOT / args.output
    if args.check_committed:
        committed = load_json(output)
        if committed != result:
            print(json.dumps({"passed": False, "error": "committed static evidence is stale", "expected": result}, indent=2))
            return 1
    else:
        write_json(output, result)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
