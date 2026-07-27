from scripts.validate_workflow import validate


def test_workflow_static_contract() -> None:
    result = validate()
    assert result["passed"], result["errors"]
    assert result["checks"]["inactive_on_import"] is True
    assert result["checks"]["all_terminal_branches_reachable"] is True
