# Runtime evidence

Run `python -m scripts.run_runtime_demo` through `scripts/run_demo.ps1` or
`scripts/run_demo.sh`. The collector writes three sanitized records here:

- `accepted-execution.json`
- `rejected-input-execution.json`
- `rejected-service-execution.json`

These files must come from a real local n8n execution. Do not substitute the
example records from `evidence/examples/` and do not copy private execution data.
