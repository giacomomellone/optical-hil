"""Reproduce the instrument at the reviewed commit in a separate checkout."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from tools.camera import ANGLES_MRAD, DISTANCE_MM, GAIN_PER_J, PITCH_UM, WIDTH
from tools.instrument import checkout, output

COUNTS_PER_PIXEL = 1 << 8
LATENCY_CYCLES = 14
CLOCK_MHZ = 25


def expected_counts(data):
    """Integer oracle using complete camera bytes, independent of RTL state."""
    if len(data) != WIDTH**2 or not sum(data):
        raise ValueError(f"Expected {WIDTH**2} bytes and nonzero intensity")
    moment = sum(i % WIDTH * byte for i, byte in enumerate(data))
    return moment * COUNTS_PER_PIXEL // sum(data)


def simulate(folder, rtl):
    result = rtl / "build/sim/measurements.json"
    result.unlink(missing_ok=True)
    subprocess.run(
        [sys.executable, "verification/simulate.py"],
        cwd=rtl,
        env={**os.environ, "FRAME_DIR": str(folder.resolve())},
        check=True,
    )
    return json.loads(result.read_text())


def verify_measurement(row, reading, data):
    name = row["frame"]
    if reading["frame"] != name or hashlib.sha256(data).hexdigest() != row["sha256"]:
        raise ValueError(f"{name}: frame identity or checksum mismatch")
    expected = expected_counts(data)
    if reading["x"] != expected or reading["cycles"] != LATENCY_CYCLES:
        raise ValueError(
            f"{name}: expected {expected} counts at {LATENCY_CYCLES} cycles, got {reading}"
        )
    return {
        **row,
        "rtl_q8": reading["x"],
        "latency_cycles": reading["cycles"],
        "rtl_error_lsb": reading["x"] - expected,
        "rounding_px": reading["x"] / COUNTS_PER_PIXEL - row["camera_px"],
    }


def replay(folder, rtl):
    camera = json.loads((folder / "camera.json").read_text())
    if [row["mrad"] for row in camera] != list(ANGLES_MRAD):
        raise ValueError("Missing or reordered pitch sequence")
    records = simulate(folder, rtl)
    return [
        verify_measurement(row, reading, (folder / row["frame"]).read_bytes())
        for row, reading in zip(camera, records, strict=True)
    ]


def main():
    folder = Path("build")
    report = {
        "pins": json.loads(Path("architecture.json").read_text())["pins"],
        "host": output("git", "rev-parse", "HEAD"),
        "config": {
            "pitch_um": PITCH_UM,
            "size": WIDTH,
            "distance_mm": DISTANCE_MM,
            "nominal_deg": 45,
            "sigma_um": 150,
            "gain": GAIN_PER_J,
            "clock_MHz": CLOCK_MHZ,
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
