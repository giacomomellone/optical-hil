import json
from pathlib import Path

import pytest

from tools.review import comparison, render, revision


def test_html_and_dependency_warning():
    result = render(
        "https://github.com/",
        {"title": "Test", "body": "<script>"},
        ({}, {}),
        ({}, {"<script>": {"provides": "x", "owner": "host", "requires": ["missing"]}}),
        [{"blob_url": "javascript:alert()"}],
    )
    assert "<script>" not in result and "javascript:" not in result
    assert "Unresolved dependencies missing" in result
    assert "<ins>" in result


def test_missing_inventory_is_not_a_removal():
    assert "no inventory" in comparison(None, {})
    assert "No declared" in comparison({}, {})


def test_pins():
    for sha in json.loads(Path("architecture.json").read_text())["pins"].values():
        revision(sha)
    with pytest.raises(ValueError):
        revision("main")
