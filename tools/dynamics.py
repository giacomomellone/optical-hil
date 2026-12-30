"""Small-angle reference plant. Quantities are in equivalent detector pixels."""

import math
from collections import deque

LIMIT_PX = 8.0
BAND_PX = 0.25


def simulate(disturbance, response=1.0, delay=0, faults=()):
    if not 0 < response <= 1 or delay < 0:
        raise ValueError("Invalid actuator or delay")
    queue = deque([0.0] * delay)
    command = position = 0.0
    errors = []
    for step, offset in enumerate(disturbance):
        if not math.isfinite(offset):
            raise ValueError("Nonfinite disturbance")
        error = offset - position
        errors.append(error)
        if step not in faults:
            command = min(LIMIT_PX, max(-LIMIT_PX, command + 0.5 * error))
        queue.append(command)
        position += response * (queue.popleft() - position)
    return errors


def metrics(errors):
    if not errors:
        raise ValueError("Missing samples")
    sign = math.copysign(1, errors[0])
    return {
        "settling_sample": next(
            (i + 1 for i in range(len(errors)) if max(map(abs, errors[i:])) < BAND_PX),
            None,
        ),
        "residual_px": errors[-1],
        "overshoot_px": max(0, max(-sign * x for x in errors)),
    }
