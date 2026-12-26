import runpy


def test_html_and_dependency_warning():
    render = runpy.run_path("tools/review.py")["render"]
    result = render(
        ({}, {}),
        ({}, {"<script>": {"provides": "x", "owner": "host", "requires": ["missing"]}}),
        [],
    )
    assert "<script>" not in result
    assert "Unresolved dependencies missing" in result
    assert 'class="changed"' in result


def test_pins():
    import json
    from pathlib import Path

    validate = runpy.run_path("tools/review.py")["revision"]
    for sha in json.loads(Path("architecture.json").read_text())["pins"].values():
        validate(sha)
