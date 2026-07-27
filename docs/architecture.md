# Architecture

## Design intent

The workflow demonstrates how an orchestration layer can consume untrusted input
and untrusted service output without treating either as automatically valid.
Every transition narrows the contract before the next component receives data.

## Components

1. **Webhook intake** accepts one bounded JSON object.
2. **Normalization** allowlists modes and scenarios, bounds the prompt, creates a
   safe request ID, and attaches synthetic source references.
3. **Service request builder** sends only the required read-only fields.
4. **Synthetic service** produces deterministic output and source provenance.
5. **Response validator** checks HTTP status, `ok`, output size, SHA-256 response
   fingerprint, read-only status, synthetic status, source IDs, revisions, and
   content hashes.
6. **Terminal evidence branches** return accepted, rejected-input, or
   rejected-service evidence with an n8n execution ID and trace ID.
7. **Runtime collector** converts each HTTP response into a stable public
   evidence record and computes a second SHA-256 fingerprint over that record.

## Trust boundaries

```mermaid
flowchart TB
    U[Untrusted request] -->|bounded JSON| N[n8n validation boundary]
    N -->|minimal read-only contract| M[Synthetic service]
    M -->|untrusted response| V[n8n response validation boundary]
    V -->|validated evidence| R[Public runtime record]
```

The mock service cannot write to a source, invoke a consequential action, or
reach a private endpoint. The workflow has no credential references.

## Failure behavior

- missing or oversized prompts return HTTP 400;
- unsupported modes or scenarios return HTTP 400;
- malformed, ungrounded, oversized, or non-read-only service responses return
  HTTP 502;
- only a complete service contract returns HTTP 200.

No rejection path silently falls through to success.

## Reproducibility

The Compose stack uses a shared n8n data volume and one-shot import and activation
containers. The main n8n container starts only after import and activation finish.
CI then calls the webhook and validates the generated evidence contracts.
