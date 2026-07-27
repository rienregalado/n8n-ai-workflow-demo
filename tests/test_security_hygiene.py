from scripts.security_scan import scan


def test_public_repository_boundary() -> None:
    result = scan()
    assert result["passed"], result["findings"]
