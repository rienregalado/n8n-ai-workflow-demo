# Release readiness

A release is ready only when all gates below pass from a clean clone.

## Static gates

```bash
python -m scripts.generate_static_evidence
python -m scripts.validate_workflow --check-committed
python -m scripts.check_code_nodes --check-committed
python -m scripts.security_scan
python -m pytest -q
```

## Runtime gates

```bash
cp .env.example .env
bash scripts/run_demo.sh
python -m scripts.validate_evidence --require-runtime
python -m scripts.render_evidence_images
```

Required runtime outcomes:

| Scenario | HTTP | Evidence status |
|---|---:|---|
| accepted | 200 | `accepted` |
| missing prompt | 400 | `rejected_input` |
| invalid service contract | 502 | `rejected_service_response` |

Every runtime record must include an execution ID, workflow ID, timestamps,
trace ID, evidence fingerprint, and the expected provenance behavior.

## Publication hygiene

```bash
python -m scripts.generate_manifest
python -m scripts.verify_manifest
git diff --check
git status --short
```

Confirm:

- `.env` is untracked;
- no `*.egg-info`, build, dist, cache, or local n8n state exists;
- all records and services are synthetic;
- no private endpoint, tenant ID, customer name, hostname, IP address, or
  credential reference appears;
- hosted CI is green;
- the release tag points to the same commit reviewed locally.
