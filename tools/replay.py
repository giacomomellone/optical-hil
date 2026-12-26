"""Reproduce the instrument at the reviewed commit in a separate checkout."""

import hashlib
import json
import os
import subprocess
import sys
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
        stderr=subprocess.DEVNULL,
        check=False,
    ).returncode:
        subprocess.run(["git", "-C", folder, "fetch", "origin", pin], check=True)
    subprocess.run(["git", "-C", folder, "checkout", "--detach", pin], check=True)
    return folder


def replay(folder, rtl):
    camera = json.loads((folder / "camera.json").read_text())
    result = rtl / "build/sim/measurements.json"
    result.unlink(missing_ok=True)
    subprocess.run(
        [sys.executable, "verification/simulate.py"],
        cwd=rtl,
        env={**os.environ, "FRAME_DIR": str(folder.resolve())},
        check=True,
    )
    records = json.loads(result.read_text())
    for row, reading in zip(camera, records, strict=True):
        data = (folder / row["frame"]).read_bytes()
        if (
            row["frame"] != reading["frame"]
            or row["sha256"] != hashlib.sha256(data).hexdigest()
        ):
            raise ValueError("Frame mismatch")
        expected = sum(i % 64 * v for i, v in enumerate(data)) * 256 // sum(data)
        if reading["x"] != expected or reading["cycles"] != 14:
            raise ValueError(reading)
        row.update(
            rtl_q8=reading["x"],
            latency_cycles=reading["cycles"],
            rtl_error_lsb=reading["x"] - expected,
            rounding_px=reading["x"] / 256 - row["camera_px"],
        )
    return camera


def main():
    folder = Path("build")
    report = {
        "pins": json.loads(Path("architecture.json").read_text())["pins"],
        "host": output("git", "rev-parse", "HEAD"),
        "config": {
            "pitch_um": 50,
            "size": 64,
            "distance_mm": 100,
            "nominal_deg": 45,
            "sigma_um": 150,
            "gain": 12500,
            "clock_MHz": 25,
        },
    }
    try:
        rtl = checkout()
        report["instrument"] = output("git", "-C", rtl, "rev-parse", "HEAD")
        report["tools"] = {
            tool: output(tool, "--version")
            for tool in ["verilator", "rustc", "uv", "python3"]
        }
        report["frames"] = replay(folder, rtl)
    except Exception as error:
        report["failure"] = str(error)
        raise
    finally:
        (folder / "report.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
