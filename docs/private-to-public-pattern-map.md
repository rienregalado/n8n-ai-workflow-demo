# Private-to-public pattern map

This repository is a clean-room, synthetic demonstration. It does not copy a
private workflow export, execution database, credential reference, endpoint,
hostname, tenant identifier, or customer record.

The public design generalizes the following operational workflow patterns:

| Operational pattern | Public synthetic representation |
|---|---|
| Normalize at the ingress boundary | `Normalize and Validate Input` Code node |
| Allowlist execution modes | `general`, `status`, and `incident_analysis` only |
| Bound request size | 12,000-character request object and 4,000-character prompt |
| Propagate correlation | request ID becomes the service and terminal trace ID |
| Attach source provenance | synthetic source ID, revision, URI, and SHA-256 hash |
| Call an adapter, not a production model directly | local `mock-ai` service |
| Bound network behavior | local Compose target, 10-second timeout, two attempts |
| Treat service output as untrusted | explicit response-contract validator |
| Fail closed | HTTP 400 and 502 terminal evidence branches |
| Preserve execution identity | n8n execution and workflow IDs in every terminal record |
| Keep publication reviewable | inactive committed export, static validators, CI gates |
| Separate evidence from claims | machine-readable JSON plus derived SVG proof cards |

## Deliberately omitted

The public workflow does not include:

- production bridge names or routes;
- private MCP or AI-routing implementations;
- credentials or credential IDs;
- customer, accounting, market, or Microsoft 365 data;
- private network topology;
- consequential write or execution authority;
- production scheduling, retention, ACL, or trade-execution behavior.

Those omissions are security controls, not missing demo features.
