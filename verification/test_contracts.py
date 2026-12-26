import re
from pathlib import Path


def test_local_links():
    for source in Path(".").glob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", source.read_text()):
            if "://" not in link and not link.startswith("#"):
                assert Path(link.split("#")[0]).is_file(), link


def test_pinned_adapter():
    import json
    import tomllib

    package = tomllib.loads(Path("Cargo.toml").read_text())
    pins = json.loads(Path("architecture.json").read_text())["pins"]
    assert package["dependencies"]["opossum_core"]["rev"] == pins["opossum"]
    assert package["bin"][0]["name"] == "trace"
    assert Path(package["bin"][0]["path"]).exists()
