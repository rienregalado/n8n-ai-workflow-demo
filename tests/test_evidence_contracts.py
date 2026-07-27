from scripts.validate_evidence import validate


def test_example_evidence_contracts() -> None:
    result = validate(require_runtime=False)
    assert result["passed"], result["errors"]



def test_each_example_has_trace_and_expected_provenance() -> None:
    from scripts.common import ROOT, load_json

    names = {
        "accepted-execution.example.json": 2,
        "rejected-input-execution.example.json": 0,
        "rejected-service-execution.example.json": 2,
    }
    for name, count in names.items():
        record = load_json(ROOT / "evidence/examples" / name)
        assert record["trace_id"]
        assert len(record["source_refs"]) == count
        assert len(record["evidence_fingerprint"]) == 64
