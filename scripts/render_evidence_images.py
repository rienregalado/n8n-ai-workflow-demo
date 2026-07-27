from __future__ import annotations

import html
from pathlib import Path

from scripts.common import ROOT, load_json

FILES = [
    ("accepted-execution.json", "accepted-execution.svg", "Accepted execution"),
    ("rejected-input-execution.json", "rejected-input-execution.svg", "Rejected input execution"),
    ("rejected-service-execution.json", "rejected-service-execution.svg", "Rejected service response"),
]


def _short(value: object, maximum: int = 86) -> str:
    text = str(value if value is not None else "")
    return text if len(text) <= maximum else text[: maximum - 3] + "..."


def _render(record: dict[str, object], title: str) -> str:
    execution = record.get("execution") if isinstance(record.get("execution"), dict) else {}
    rows = [
        ("Scenario", record.get("scenario")),
        ("HTTP status", record.get("http_status")),
        ("Execution ID", execution.get("execution_id")),
        ("Workflow ID", execution.get("workflow_id")),
        ("Execution mode", execution.get("execution_mode")),
        ("Result", execution.get("status")),
        ("Trace ID", record.get("trace_id")),
        ("Source count", len(record.get("source_refs", [])) if isinstance(record.get("source_refs"), list) else 0),
        ("Evidence fingerprint", record.get("evidence_fingerprint")),
        ("Synthetic", record.get("synthetic")),
        ("Read only", record.get("read_only")),
    ]
    escaped_title = html.escape(title)
    lines = []
    y = 98
    for label, value in rows:
        lines.append(f'<text x="48" y="{y}" class="label">{html.escape(str(label))}</text>')
        lines.append(f'<text x="245" y="{y}" class="value">{html.escape(_short(value))}</text>')
        y += 42
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="610" viewBox="0 0 1100 610">
  <rect width="1100" height="610" rx="20" fill="#10141c"/>
  <rect x="24" y="24" width="1052" height="562" rx="16" fill="#171d28" stroke="#39445a"/>
  <text x="48" y="62" class="title">{escaped_title}</text>
  <style>
    .title {{ fill: #f4f7fb; font: 700 25px system-ui, sans-serif; }}
    .label {{ fill: #9fb0c8; font: 600 17px system-ui, sans-serif; }}
    .value {{ fill: #e8edf5; font: 16px ui-monospace, SFMono-Regular, Consolas, monospace; }}
  </style>
  {''.join(lines)}
</svg>"""


def main() -> int:
    source = ROOT / "evidence/runtime"
    target = ROOT / "docs/images"
    target.mkdir(parents=True, exist_ok=True)
    missing = []
    for source_name, target_name, title in FILES:
        path = source / source_name
        if not path.exists():
            missing.append(str(path.relative_to(ROOT)))
            continue
        (target / target_name).write_text(_render(load_json(path), title), encoding="utf-8", newline="\n")
        print(f"rendered {target_name}")
    if missing:
        print("missing runtime evidence: " + ", ".join(missing))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
