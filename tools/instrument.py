"""Reproduce the instrument at the reviewed commit in a separate checkout."""

import json
import os
import subprocess
from pathlib import Path


def output(*args):
    return subprocess.check_output(args, text=True).strip()


def checkout():
    if override := os.getenv("RTL_DIR"):
        return Path(override).resolve()
    folder = Path("build/instrument").resolve()
    pin = json.loads(Path("architecture.json").read_text())["pins"][
        "beam-controller-fpga"
    ]
    if not folder.exists():
        subprocess.run(
            [
                "git",
                "clone",
                "--no-checkout",
                "https://github.com/giacomomellone/beam-controller-fpga.git",
                folder,
            ],
            check=True,
        )
    if (
        output("git", "-C", folder, "status", "--porcelain")
        and (folder / "rtl").exists()
    ):
        raise RuntimeError("Dirty instrument checkout")
    if subprocess.run(
        ["git", "-C", folder, "cat-file", "-e", pin + "^{commit}"],
        check=False,
        stderr=subprocess.DEVNULL,
    ).returncode:
        subprocess.run(["git", "-C", folder, "fetch", "origin", pin], check=True)
    subprocess.run(["git", "-C", folder, "checkout", "--detach", pin], check=True)
    return folder


if __name__ == "__main__":
    subprocess.run(["just", "synth"], cwd=checkout(), check=True)
