import os
from pathlib import Path

from cocotb_tools.runner import get_runner

from tools.instrument import checkout

host = Path.cwd()
rtl = checkout() / "rtl"
build = host / "build/feedback"
runner = get_runner("verilator")
runner.build(
    sources=[*sorted(rtl.rglob("*.sv")), host / "fpga/loop_top.sv"],
    hdl_toplevel="loop_top",
    build_dir=build,
    timescale=("1ns", "1ps"),
)
os.environ["TRACE_EXE"] = str(host / "target/debug/trace")
runner.test(hdl_toplevel="loop_top", test_module="tools.feedback", build_dir=build)
