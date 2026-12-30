"""Convert weighted detector hits into a stationary physical raster."""

import hashlib
import json
from pathlib import Path

import numpy as np

PITCH_UM = 50
WIDTH = 64
CENTER_PX = (WIDTH - 1) / 2
DISTANCE_MM = 100
GAIN_PER_J = 12500
MAX_BYTE = 255
ANGLES_MRAD = (0, 1, -1, 0)
OPTICAL_LIMIT_PX = 0.01
CAMERA_LIMIT_PX = 0.05
REPEAT_LIMIT_PX = 1e-8


def predicted_column(pitch_mrad):
    # Reflection doubles the pitch change. Positive pitch decreases column.
    angle_rad = pitch_mrad / 1000
    shift_um = DISTANCE_MM * 1000 * np.tan(2 * angle_rad)
    return float(CENTER_PX - shift_um / PITCH_UM)


def raster(x_um, y_um, energy_j):
    if not np.all(np.isfinite([x_um, y_um, energy_j])) or np.any(energy_j < 0):
        raise ValueError(
            "Detector hits require finite coordinates and nonnegative energy"
        )
    col = np.floor(x_um / PITCH_UM + WIDTH / 2).astype(int)
    row = np.floor(y_um / PITCH_UM + WIDTH / 2).astype(int)
    valid = (row >= 0) & (col >= 0) & (row < WIDTH) & (col < WIDTH)
    image = np.zeros((WIDTH, WIDTH))
    np.add.at(image, (row[valid], col[valid]), energy_j[valid])
    return np.clip(np.rint(image * GAIN_PER_J), 0, MAX_BYTE).astype(np.uint8)


def capture(hits):
    energy = hits["joules"]
    if not len(energy) or energy.sum() <= 0:
        raise ValueError("No illuminated rays")
    image = raster(hits["x_um"], hits["y_um"], energy)
    if not image.any():
        raise ValueError("Blank camera")
    optical = CENTER_PX + float(np.average(hits["x_um"], weights=energy)) / PITCH_UM
    measured = float(np.average(np.arange(WIDTH), weights=image.sum(axis=0)))
    return image, optical, measured


def select(hits, scene, frame, pitch):
    group = hits[(hits["scene"] == scene) & (hits["frame"] == frame)]
    if not len(group) or not np.all(group["mrad"] == pitch):
        raise ValueError(
            f"{scene} frame {frame}: missing hits or wrong pitch, expected {pitch} mrad"
        )
    return capture(group)


def verify_frame(hits, index, pitch):
    image, optical, camera = select(hits, "reuse", index, pitch)
    for scene, frame in (("repeat", index), (f"fresh{index}", 0)):
        other = select(hits, scene, frame, pitch)
        label = f"{scene} frame {frame} at {pitch} mrad"
        np.testing.assert_array_equal(image, other[0], err_msg=label)
        np.testing.assert_allclose(
            [optical, camera], other[1:], rtol=0, atol=REPEAT_LIMIT_PX, err_msg=label
        )
    predicted = predicted_column(pitch)
    if abs(optical - predicted) > OPTICAL_LIMIT_PX:
        raise ValueError(
            f"Frame {index}: expected {predicted} px, optical centroid {optical} px"
        )
    if abs(camera - optical) > CAMERA_LIMIT_PX:
        raise ValueError(
            f"Frame {index}: optical {optical} px, raster centroid {camera} px"
        )
    return image, {
        "frame": f"{index}.raw",
        "mrad": pitch,
        "sha256": hashlib.sha256(image.tobytes()).hexdigest(),
        "optical_px": optical,
        "predicted_px": predicted,
        "camera_px": camera,
        "camera_error_px": camera - optical,
    }


def record(folder):
    hits = np.genfromtxt(
        folder / "hits.csv", delimiter=",", names=True, dtype=None, encoding="utf8"
    )
    report = []
    for index, pitch in enumerate(ANGLES_MRAD):
        image, row = verify_frame(hits, index, pitch)
        (folder / row["frame"]).write_bytes(image.tobytes())
        report.append(row)
    if report[0]["sha256"] != report[-1]["sha256"]:
        raise ValueError("Return to nominal changed the image")
    (folder / "camera.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    record(Path("build"))
