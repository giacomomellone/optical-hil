"""Read only GitHub JSON. Never check out or execute proposed code during review."""

import base64
import json
import re
import subprocess
import sys
import tempfile
from html import escape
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


def reproduce(repo, base, head):
    with tempfile.TemporaryDirectory() as tmp:
        for label, sha in [("base", base), ("head", head)]:
            path = Path(tmp) / label
            git = ["git", "-C", str(Path.cwd().parent / repo)]
            subprocess.run([*git, "fetch", "origin", sha], check=True)
            subprocess.run([*git, "worktree", "add", "--detach", path, sha], check=True)
            try:
                subprocess.run(
                    ["nix", "develop", "-c", "just", "ci"], cwd=path, check=True
                )
            finally:
                subprocess.run(
                    [*git, "worktree", "remove", "--force", path], check=True
                )


def resolve(repo, sha, host):
    system = inventory(HIL, sha if repo == HIL else host)
    pins = {**system.get("pins", {}), HIL: host, repo: sha}
    components = system.get("components", {}).copy()
    if FPGA in pins:
        instrument = inventory(FPGA, pins[FPGA])
        components.update(instrument.get("components", {}))
        if repo == FPGA and not instrument:
            return pins, None
    return pins, components if system or repo == FPGA else None


def describe(name, component, components):
    dependencies = set(component["requires"])
    missing = dependencies - components.keys()
    detail = f"{name} · {component['owner']} · {component['provides']}"
    if dependencies:
        detail += " · uses " + ", ".join(sorted(dependencies))
    if missing:
        detail += " · Unresolved dependencies " + ", ".join(sorted(missing))
    return escape(detail)


def comparison(before, after):
    if before is None or after is None:
        return "<p>A revision has no inventory. Use the source diff to verify the change.</p>"
    changes = []
    for name in sorted(before.keys() | after.keys()):
        if before.get(name) == after.get(name):
            continue
        if name in before:
            changes.append(f"<p><del>{describe(name, before[name], before)}</del></p>")
        if name in after:
            changes.append(f"<p><ins>{describe(name, after[name], after)}</ins></p>")
    return "".join(changes) or "<p>No declared component changes.</p>"


def context(pins, components):
    links = []
    for repo in (HIL, FPGA, "opossum"):
        if repo in pins:
            sha = revision(pins[repo])
            links.append(
                f'<a href="https://github.com/{OWNER}/{repo}/tree/{sha}">{repo} {sha[:8]}</a>'
            )
    rows = [
        f"<p>{describe(name, c, components)}</p>"
        for name, c in sorted((components or {}).items())
    ]
    return " · ".join(links) + "".join(rows)


def render(url, pr, before, after, files):
    contracts = []
    sources = []
    for item in files:
        link = item["blob_url"]
        if not link.startswith("https://github.com/"):
            continue
        name = item["filename"]
        group = contracts if name.startswith("docs/") else sources
        group.append(
            f'<li>{escape(item["status"])} <a href="{escape(link)}">{escape(name)}</a></li>'
        )
    objective = (pr.get("body") or "").strip().split("\n\n")[0]
    return f"""<!doctype html><meta charset="utf-8"><title>{escape(pr["title"])}</title>
<style>
body{{font:17px/1.5 system-ui;max-width:54rem;margin:4% auto;padding:1rem;color:#153858;overflow-wrap:anywhere}}
a{{color:#125d91}} ins,del{{padding:.2em}} ins{{background:#daf6e8}} del{{background:#ffe5de}}
details{{margin-top:1em}} summary{{cursor:pointer}}
</style>
<h1>{escape(pr["title"])}</h1><p>{escape(objective)}</p>
<a href="{url}">Decision and evidence</a> · <a href="{url}/checks">Checks</a> · <a href="{url}/files">Full diff</a>
<h2>Component changes</h2>{comparison(before[1], after[1])}
{"<h2>Specifications, interfaces and diagrams</h2><ul>" + "".join(contracts) + "</ul>" if contracts else ""}
<details><summary>Before</summary>{context(*before)}</details>
<details><summary>After</summary>{context(*after)}</details>
<details><summary>Other changed files</summary><ul>{"".join(sources)}</ul></details>"""


def changed_files(repo, num):
    for page in range(1, 31):
        batch = api(repo, f"pulls/{num}/files?per_page=100&page={page}")
        yield from batch
        if len(batch) < 100:
            return


def main(mode, url):
    match = re.fullmatch(
        r"https://github\.com/giacomomellone/(optical-hil|beam-controller-fpga)/pull/([0-9]+)",
        url,
    )
    if not match:
        raise ValueError("Expected a personal instrument or HIL pull request")
    repo, num = match.groups()
    pr = api(repo, "pulls/" + num)
    base, head = [revision(pr[key]["sha"]) for key in ("base", "head")]
    if mode == "reproduce":
        return reproduce(repo, base, head)
    host = revision(
        subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    )
    report = render(
        url,
        pr,
        resolve(repo, base, host),
        resolve(repo, head, host),
        changed_files(repo, num),
    )
    with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as out:
        out.write(report)
        print(Path(out.name).as_uri())


if __name__ == "__main__":
    main(*sys.argv[1:])
