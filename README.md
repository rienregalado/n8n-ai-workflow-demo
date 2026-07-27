# n8n AI Workflow Demo

A reproducible public demonstration of an operational n8n pattern: bounded
webhook intake, input normalization, a synthetic read-only service call,
strict response validation, fail-closed branching, and source-attributed
evidence.

**Every request, source, response, identifier, and service in this repository is
synthetic.** The project does not contain private workflows, customer data,
credentials, tenant identifiers, internal endpoints, or production exports.

![Sanitized workflow overview](docs/images/workflow-overview.svg)

## What this proves

- an inactive-on-import n8n workflow can be validated as code;
- accepted, rejected-input, and invalid-service-response paths terminate
  explicitly;
- trace IDs, n8n execution IDs, source revisions, content hashes, and response
  fingerprints survive the orchestration path;
- a service response is rejected unless it is bounded, read-only, synthetic,
  source-grounded, and structurally valid;
- local Docker runtime evidence can be regenerated without credentials or a
  hosted model;
- CI uses the same `python -m ...` invocation pattern as local validation.

## Architecture

```mermaid
flowchart LR
    A[POST synthetic request] --> B[Normalize and bound input]
    B -->|invalid| C[HTTP 400 evidence]
    B -->|valid| D[Build read-only service request]
    D --> E[Local synthetic service]
    E --> F[Validate output, sources, hashes, trace]
    F -->|valid| G[HTTP 200 accepted evidence]
    F -->|invalid| H[HTTP 502 rejected-service evidence]
```

The mock service is reachable only on the Compose network. n8n is bound to
`127.0.0.1`, and the committed workflow export remains inactive.

## Quick start

Prerequisites: Docker with Compose, Python 3.11+, and Node.js for Code-node
syntax validation.

```bash
python -m pip install -e ".[dev]"
cp .env.example .env
bash scripts/run_demo.sh
```

PowerShell:

```powershell
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
.\scripts\run_demo.ps1
```

The runtime script starts a real local n8n instance, imports and activates only
the synthetic workflow, submits all three scenarios, validates the responses,
and writes sanitized proof under `evidence/runtime/`.

## Validation

```bash
python -m scripts.validate_workflow --check-committed
python -m scripts.check_code_nodes --check-committed
python -m scripts.security_scan
python -m pytest -q
python -m scripts.verify_manifest
```

After runtime evidence exists:

```bash
python -m scripts.validate_evidence --require-runtime
python -m scripts.render_evidence_images
python -m scripts.generate_manifest
python -m scripts.verify_manifest
```

## Design and reviewer context

- [Architecture](docs/architecture.md)
- [Case study](docs/case-study.md)
- [Private-to-public pattern map](docs/private-to-public-pattern-map.md)
- [Demo runbook](docs/demo-run.md)
- [Evidence contract](docs/evidence-contract.md)
- [Release readiness](docs/release-readiness.md)
- [Validation report](VALIDATION_REPORT.md)

## Evidence map

| Evidence | Purpose |
|---|---|
| `evidence/static/workflow-validation.json` | Structural and policy validation |
| `evidence/static/code-node-validation.json` | JavaScript syntax validation |
| `evidence/runtime/accepted-execution.json` | Successful n8n webhook execution |
| `evidence/runtime/rejected-input-execution.json` | Fail-closed request rejection |
| `evidence/runtime/rejected-service-execution.json` | Fail-closed service-contract rejection |
| `docs/images/*-execution.svg` | Sanitized images rendered from runtime JSON |

The authoritative proof is the JSON evidence. The SVG images are rendered from
those records to avoid publishing raw UI screenshots that may contain unrelated
instance metadata. Optional raw UI capture guidance is available in
[`docs/images/SCREENSHOT_CHECKLIST.md`](docs/images/SCREENSHOT_CHECKLIST.md).

## Role relevance

This repository demonstrates practical workflow engineering relevant to AI
platform, integration, automation, and backend roles: API contracts, bounded
inputs, provenance, deterministic failure handling, containerized local testing,
CI/CD, evidence generation, and public/private boundary design.

## Claim boundary

This is a runnable proof of reusable engineering patterns, not a replica of a
private production environment. The private systems that informed the design
remain private; only generalized, synthetic patterns are published here.
