import re
from pathlib import Path
from xml.etree import ElementTree


def test_local_links():
    for source in [*Path(".").glob("*.md"), *Path("docs").rglob("*.md")]:
        for link in re.findall(r"\]\(([^)]+)\)", source.read_text()):
            if "://" not in link and not link.startswith("#"):
                assert (source.parent / link.split("#")[0]).is_file(), (source, link)


def test_diagram_titles():
    for file in Path("docs").rglob("*.svg"):
        assert ElementTree.parse(file).findtext("{*}title"), file
