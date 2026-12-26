import io
import json
import os
import subprocess
from pathlib import Path

import cocotb
import numpy as np
from camera import capture
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


def trace_frame(pitch):
    csv = subprocess.check_output([os.environ["TRACE_EXE"], str(pitch)], text=True)
    rays = np.genfromtxt(
        io.StringIO(csv), delimiter=",", names=True, dtype=None, encoding="utf8"
    )
    image, position, camera = capture(rays)
    return image, position, camera


@cocotb.test()
async def lockstep(dut):
    cocotb.start_soon(Clock(dut.clk, 40, unit="ns").start())

    async def edge():
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

    dut.reset.value = 1
    dut.valid.value = 0
    await edge()
    dut.reset.value = 0
    command = 0
    records = []
    for sample in range(12):
        # A constant -1 mrad disturbance, with an ideal actuator.
        pitch = -1 + command / (256 * 4)
        image, position, camera = trace_frame(pitch)
        data = image.tobytes()
        dut.valid.value = 1
        for i, pixel in enumerate(data):
            dut.start.value = int(i == 0)
            dut.last.value = int(i == len(data) - 1)
            dut.pixel.value = pixel
            await edge()
        dut.valid.value = 0
        for _ in range(14):
            await edge()
        assert dut.done.value == 1 and dut.good.value == 1
        measured = int(dut.x.value)
        assert measured == sum(i % 64 * v for i, v in enumerate(data)) * 256 // sum(
            data
        )
        await edge()
        expected = max(-2048, min(2048, command + (measured - 8064) // 2))
        command = dut.command.value.to_signed()
        assert command == expected and dut.fault.value == 0
        records.append(
            {
                "step": sample,
                "mrad": pitch,
                "camera": camera,
                "error": position - 31.5,
                "command": command,
            }
        )
        Path("loop.json").write_text(json.dumps(records, indent=2))
    assert abs(records[-1]["error"]) < 0.25
