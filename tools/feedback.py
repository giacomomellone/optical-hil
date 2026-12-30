"""One physical observation per RTL correction, with an ideal actuator."""

import io
import json
import os
import subprocess
from pathlib import Path

import cocotb
import numpy as np
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

from tools.camera import CENTER_PX, capture
from tools.dynamics import BAND_PX, LIMIT_PX, metrics
from tools.replay import CLOCK_MHZ, COUNTS_PER_PIXEL, LATENCY_CYCLES, expected_counts

INITIAL_PITCH_MRAD = -1.0
MRAD_PER_PIXEL = 0.25
SAMPLES = 12
CENTER_COUNTS = int(CENTER_PX * COUNTS_PER_PIXEL)
LIMIT_COUNTS = int(LIMIT_PX * COUNTS_PER_PIXEL)


def trace_frame(pitch_mrad):
    csv = subprocess.check_output([os.environ["TRACE_EXE"], str(pitch_mrad)], text=True)
    rays = np.genfromtxt(
        io.StringIO(csv), delimiter=",", names=True, dtype=None, encoding="utf8"
    )
    return capture(rays)


def expected_command(previous, measurement):
    correction = (measurement - CENTER_COUNTS) // 2
    return max(-LIMIT_COUNTS, min(LIMIT_COUNTS, previous + correction))


async def edge(dut):
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")


async def drive_frame(dut, data):
    dut.valid.value = 1
    for i, byte in enumerate(data):
        dut.start.value = i == 0
        dut.last.value = i == len(data) - 1
        dut.pixel.value = byte
        await edge(dut)
    dut.valid.value = 0


async def read_correction(dut, previous, data, step):
    for cycle in range(LATENCY_CYCLES):
        assert not dut.done.value, f"Step {step}: early result at cycle {cycle}"
        await edge(dut)
    assert dut.done.value and dut.good.value, f"Step {step}: expected valid centroid"
    measured = int(dut.x.value)
    expected = expected_counts(data)
    assert measured == expected, (
        f"Step {step}: expected {expected} counts, got {measured}"
    )
    await edge(dut)
    command = dut.command.value.to_signed()
    expected = expected_command(previous, measured)
    assert command == expected and not dut.fault.value, (
        f"Step {step}: expected command {expected}, got {command}, fault {dut.fault.value}"
    )
    return command


@cocotb.test()
async def lockstep(dut):
    cocotb.start_soon(Clock(dut.clk, 1000 // CLOCK_MHZ, unit="ns").start())
    dut.reset.value = 1
    dut.valid.value = 0
    await edge(dut)
    dut.reset.value = 0
    command = 0
    records = []
    for step in range(SAMPLES):
        pitch = INITIAL_PITCH_MRAD + command / COUNTS_PER_PIXEL * MRAD_PER_PIXEL
        image, position, camera = trace_frame(pitch)
        data = image.tobytes()
        await drive_frame(dut, data)
        command = await read_correction(dut, command, data, step)
        records.append(
            {
                "step": step,
                "mrad": pitch,
                "camera": camera,
                "error": position - CENTER_PX,
                "command": command,
            }
        )
        Path("loop.json").write_text(json.dumps(records, indent=2))
    summary = metrics([row["error"] for row in records])
    Path("metrics.json").write_text(json.dumps(summary, indent=2))
    assert abs(summary["residual_px"]) < BAND_PX, summary
