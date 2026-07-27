from scripts.check_code_nodes import validate


def test_code_node_javascript_parses() -> None:
    result = validate()
    assert result["passed"], result["errors"]
    assert result["checks"]["code_node_count"] == 6


def test_code_nodes_do_not_contain_double_brace_template_literals() -> None:
    from scripts.common import WORKFLOW_PATH, load_json

    workflow = load_json(WORKFLOW_PATH)
    for node in workflow["nodes"]:
        if node.get("type") == "n8n-nodes-base.code":
            assert "${{" not in node.get("parameters", {}).get("jsCode", "")
