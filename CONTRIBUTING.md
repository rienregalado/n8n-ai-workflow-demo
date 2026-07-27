# Contributing

Keep every fixture and service synthetic. Do not add production workflow exports,
credential references, customer data, tenant identifiers, private endpoints,
private hostnames, or raw execution logs.

Before opening a pull request:

```bash
python -m scripts.generate_static_evidence
python -m scripts.validate_workflow --check-committed
python -m scripts.check_code_nodes --check-committed
python -m scripts.security_scan
python -m pytest -q
python -m scripts.verify_manifest
```

Workflow changes must preserve inactive import state, explicit terminal branches,
bounded network behavior, and evidence provenance.
