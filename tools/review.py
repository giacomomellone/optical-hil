"""Read only GitHub JSON. Never check out or execute proposed code during review."""

import base64
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

OWNER = "giacomomellone"
HIL = "optical-hil"
FPGA = "beam-controller-fpga"


def api(repo, route):
    return json.loads(
        subprocess.check_output(["gh", "api", f"repos/{OWNER}/{repo}/{route}"])
    )


def revision(value):
    if not re.fullmatch("[a-f0-9]{40}", value):
        raise ValueError("Expected a complete commit ID")
    return value


def inventory(repo, sha):
    tree = api(repo, f"git/trees/{revision(sha)}")["tree"]
    if not any(item["path"] == "architecture.json" for item in tree):
        return {}
    blob = api(repo, f"contents/architecture.json?ref={sha}")
    return json.loads(base64.b64decode(blob["content"]))


def resolve(repo, sha):
    host = (
        sha
        if repo == HIL
        else revision(
            json.loads(Path("architecture.json").read_text())["pins"].get(
                "optical-hil",
                subprocess.check_output(
                    ["git", "rev-parse", "HEAD"], text=True
                ).strip(),
            )
        )
    )
    system = inventory(HIL, host)
    pins = system.get("pins", {}).copy()
    pins[HIL] = host
    pins[repo] = sha
    components = system.get("components", {}).copy()
    if FPGA in pins:
        components.update(inventory(FPGA, pins[FPGA]).get("components", {}))
    return pins, components


def render(before, after, files):
    escape = html.escape
    body = [
        "<!doctype html><meta charset=utf-8><title>System review</title><style>body{font:16px system-ui;margin:4%;color:#142942}main{display:grid;grid-template-columns:1fr 1fr;gap:2rem}article{padding:1rem;margin:1rem 0;background:#eef3f8}section:first-child .changed{background:#ffdfdf}.changed{background:#d4f7df}small{display:block;overflow-wrap:anywhere}</style><h1>System review</h1><main>"
    ]
    for title, (pins, components), peer in [
        ("Before", before, after[1]),
        ("After", after, before[1]),
    ]:
        body.append(f"<section><h2>{title}</h2>")
        for project in (HIL, FPGA, "opossum"):
            if project in pins:
                sha = revision(pins[project])
                url = f"https://github.com/{OWNER}/{project}/tree/{sha}"
                body.append(
                    f'<small><a href="{url}">{project} {sha}</a> · <a href="{url}/docs/decisions">Decisions</a> · <a href="{url}/INTERFACES.md">Interfaces</a></small>'
                )
        if not components:
            body.append("<p>No inventory at this revision</p>")
        for name, c in sorted(components.items()):
            changed = "changed" if peer.get(name) != c else "same"
            deps = " + ".join(c["requires"]) or "input"
            missing = set(c["requires"]) - components.keys()
            body.append(
                f'<article class="{changed}">{escape(deps)} → <b>{escape(name)}</b> ○ {escape(c["provides"])}<small>{escape(c["owner"])}</small>'
            )
            if missing:
                body.append(
                    "Unresolved dependencies " + escape(", ".join(sorted(missing)))
                )
            body.append("</article>")
        body.append("</section>")
    body.append("</main><h2>Files</h2>")
    for item in files:
        url = item["blob_url"]
        if url.startswith("https://github.com/"):
            body.append(
                f'<p><a href="{escape(url)}">{escape(item["filename"])}</a></p>'
            )
    return "".join(body)


def main(mode, url):
    match = re.fullmatch(
        r"https://github.com/giacomomellone/(optical-hil|beam-controller-fpga)/pull/([0-9]+)",
        url,
    )
    if not match:
        raise ValueError("Expected a personal instrument or HIL pull request")
    repo, num = match.groups()
    pr = api(repo, "pulls/" + num)
    base, head = [revision(pr[key]["sha"]) for key in ("base", "head")]
    if mode == "reproduce":
        with tempfile.TemporaryDirectory() as tmp:
            for label, sha in [("base", base), ("head", head)]:
                path = Path(tmp) / label
                git = ["git", "-C", str(Path.cwd().parent / repo)]
                subprocess.run([*git, "fetch", "origin", sha], check=True)
                subprocess.run(
                    [*git, "worktree", "add", "--detach", path, sha], check=True
                )
                try:
                    subprocess.run(
                        ["nix", "develop", "-c", "just", "ci"], cwd=path, check=True
                    )
                finally:
                    subprocess.run(
                        [*git, "worktree", "remove", "--force", path], check=True
                    )
        return
    files = []
    for page in range(1, 32):
        batch = api(repo, f"pulls/{num}/files?per_page=100&page={page}")
        files.extend(batch)
        if len(batch) < 100:
            break
    report = render(resolve(repo, base), resolve(repo, head), files)
    with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as out:
        out.write(report)
        print(Path(out.name).as_uri())


if __name__ == "__main__":
    main(*sys.argv[1:])
