import runpy

import pytest

model = runpy.run_path("tools/dynamics.py")
simulate = model["simulate"]
metrics = model["metrics"]


def test_step_response():
    step = [4.0] * 12
    ideal = metrics(simulate(step))
    assert ideal["settling_sample"] == 6
    assert ideal["overshoot_px"] == 0
    assert metrics(simulate(step, delay=1))["overshoot_px"] > 0
    assert metrics(simulate(step, response=0.5))["settling_sample"] > 6
    assert simulate(step, faults=[0])[1] == 4
    assert simulate([0] * 4 + step)[4:] == simulate(step)
    assert simulate([16] * 12)[-1] == 8
    with pytest.raises(ValueError):
        simulate(step, delay=-1)
