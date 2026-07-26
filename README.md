# n8n AI Workflow Demo

A sanitized n8n workflow showing a complete, inspectable path from webhook
intake to a synthetic AI/service call, response validation, fail-closed
branching, and structured evidence output.

The workflow contains no credentials, private endpoints, customer records, or
production exports. A local mock service is included so the flow can be tested
without an API key or hosted model.

## Demonstrated flow

```mermaid
flowchart LR
    W[Webhook] --> N[Normalize and validate]
    N -->|valid| R[Build service request]
    N -->|invalid| X[Rejected evidence]
    R --> H[Mock AI service]
    H --> V[Validate service response]
    V -->|valid| E[Accepted evidence]
    V -->|invalid| F[Failure evidence]
    E --> S[HTTP 200]
    X --> B[HTTP 400]
    F --> G[HTTP 502]
```

## Quick start

```bash
cp .env.example .env
# Replace the local-only placeholder values in .env.
docker compose up --build -d
```

Open `http://localhost:5678`, create the initial local n8n owner account, and
import:

```text
workflows/sanitized-ai-evidence-workflow.json
```

Review the workflow, then activate it locally. Submit a synthetic request:

```bash
curl -sS -X POST http://localhost:5678/webhook/synthetic-ai-evidence \
  -H 'content-type: application/json' \
  -d '{"prompt":"Report the synthetic readiness evidence","mode":"status"}'
```

Stop the demo with:

```bash
docker compose down
```

## Static validation

```bash
python -m pip install -e ".[dev]"
python scripts/validate_workflow.py
pytest -q
python scripts/generate_sample_evidence.py
```

The validator checks inactive import state, unique node IDs/names, resolved
connections, credential absence, private endpoint absence, bounded HTTP
configuration, expected fail-closed branches, and terminal response nodes.

## Security notes

n8n workflow exports may contain credential names and IDs even when secret
values are stored separately. This export contains no credential references at
all. The mock service is synthetic and should not be mistaken for an
authentication boundary or a production model gateway.
