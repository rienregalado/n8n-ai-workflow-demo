from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from scripts.check_code_nodes import validate as validate_code_nodes
from scripts.common import ROOT
from scripts.security_scan import scan
from scripts.validate_evidence import validate as validate_evidence
from scripts.validate_workflow import validate as validate_workflow


def mark(value: bool) -> str:
    return "PASS" if value else "FAIL"


def main() -> int:
    workflow = validate_workflow()
    code_nodes = validate_code_nodes()
    security = scan()
    examples = validate_evidence(require_runtime=False)
    runtime_dir = ROOT / "evidence/runtime"
    runtime_present = all(
        (runtime_dir / name).exists()
        for name in (
            "accepted-execution.json",
            "rejected-input-execution.json",
            "rejected-service-execution.json",
        )
    )
    runtime = validate_evidence(require_runtime=True) if runtime_present else None
    rows = [
        ("Workflow structure and policy", bool(workflow["passed"])),
        ("Code-node JavaScript syntax", bool(code_nodes["passed"])),
        ("Public repository boundary", bool(security["passed"])),
        ("Example evidence contracts", bool(examples["passed"])),
    ]
    if runtime is not None:
        rows.append(("Real local n8n runtime evidence", bool(runtime["passed"])))

    overall = all(value for _, value in rows)
    generated = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    lines = [
        "# Validation report",
        "",
        f"- Generated: `{generated}`",
        f"- Static result: **{mark(overall if runtime is None else all(value for name, value in rows if name != 'Real local n8n runtime evidence'))}**",
        f"- Runtime result: **{mark(bool(runtime and runtime['passed'])) if runtime is not None else 'PENDING'}**",
        "",
        "| Gate | Result |",
        "|---|---|",
    ]
    for name, value in rows:
        lines.append(f"| {name} | {mark(value)} |")
    if runtime is None:
        lines.extend(
            [
                "",
                "## Runtime boundary",
                "",
                "No runtime claim is made by this report. Run the disposable Compose demo",
                "and regenerate the report after the three files under `evidence/runtime/`",
                "have been captured and validated.",
            ]
        )
    lines.extend(
        [
            "",
            "## Scope",
            "",
            "All fixtures and services are synthetic. This report does not validate or",
            "disclose any private production workflow, endpoint, credential, tenant, or",
            "customer record.",
            "",
        ]
    )
    (ROOT / "VALIDATION_REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"wrote VALIDATION_REPORT.md ({'runtime included' if runtime else 'runtime pending'})")
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
