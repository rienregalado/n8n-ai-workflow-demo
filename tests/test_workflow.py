from scripts.validate_workflow import validate


def test_workflow_passes_static_validation():
    assert validate() == []
