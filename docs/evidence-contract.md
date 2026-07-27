# Evidence contract

Runtime records use `schemas/execution-evidence.schema.json`.

## Required top-level fields

- `schema_version`
- `capture_kind`
- `scenario`
- `captured_at`
- `http_status`
- `request`
- `workflow_response`
- `execution`
- `trace_id`
- `source_refs`
- `response_fingerprint`
- `evidence_fingerprint`
- `synthetic`
- `read_only`

The evidence fingerprint is SHA-256 over canonical JSON after removing the
`evidence_fingerprint` field itself. This detects accidental edits to a checked-in
runtime record.

## Scenario expectations

| Scenario | HTTP | Terminal status |
|---|---:|---|
| accepted | 200 | accepted |
| rejected_input | 400 | rejected_input |
| rejected_service_response | 502 | rejected_service_response |

A record is not runtime proof merely because it satisfies the schema. Release
validation also requires `capture_kind=runtime` and the three expected files in
`evidence/runtime/`.
