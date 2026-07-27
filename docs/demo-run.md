# Demo run

## 1. Resolve the repository root

PowerShell:

```powershell
$RepoRoot = (& git rev-parse --show-toplevel).Trim()
Set-Location $RepoRoot
```

Bash:

```bash
cd "$(git rev-parse --show-toplevel)"
```

## 2. Clean local packaging debris

```powershell
.\scripts\cleanup_local.ps1
```

## 3. Install validation dependencies

```powershell
python -m pip install -e ".[dev]"
```

## 4. Run static gates

```powershell
python -m scripts.generate_static_evidence
python -m scripts.validate_workflow --check-committed
python -m scripts.check_code_nodes --check-committed
python -m scripts.security_scan
python -m pytest -q
```

## 5. Run the real local n8n proof

```powershell
Copy-Item .env.example .env -Force
.\scripts\run_demo.ps1
```

Expected files:

```text
evidence/runtime/accepted-execution.json
evidence/runtime/rejected-input-execution.json
evidence/runtime/rejected-service-execution.json
docs/images/accepted-execution.svg
docs/images/rejected-input-execution.svg
docs/images/rejected-service-execution.svg
```

## 6. Review evidence

Each runtime record must show:

- `capture_kind=runtime`;
- an n8n execution ID;
- a workflow ID and name;
- the expected HTTP and terminal status;
- `synthetic=true` and `read_only=true`;
- a trace ID;
- source IDs, revisions, and hashes for the accepted and service-rejection paths;
- a valid evidence fingerprint.

## 7. Prepare the release

```powershell
.\scripts\prepare_release.ps1 -Version v1.1.0
```

Do not commit `.env`. Review all runtime JSON and rendered SVGs before adding
them to Git.
