"""Fixed detector rasterization and numerical acceptance checks."""

import hashlib
import json
from pathlib import Path

import numpy as np

PITCH = 50
WIDTH = 64
CENTER = (WIDTH - 1) / 2
ANGLES = [0, 1, -1, 0]
# Fixed conversion gain, one count per 80 microjoules.
GAIN = 12500


def raster(x, y, energy):
    if not np.all(np.isfinite([x, y, energy])) or np.any(energy < 0):
        raise ValueError("Invalid ray")
    col = np.floor(x / PITCH + WIDTH / 2).astype(int)
    row = np.floor(y / PITCH + WIDTH / 2).astype(int)
    valid = (row >= 0) & (col >= 0) & (row < WIDTH) & (col < WIDTH)
    image = np.zeros((WIDTH, WIDTH))
    np.add.at(image, (row[valid], col[valid]), energy[valid])
    return np.clip(np.rint(image * GAIN), 0, 255).astype(np.uint8)


def capture(hits):
    x, y, e = hits["x_um"], hits["y_um"], hits["joules"]
    if not len(e) or e.sum() <= 0:
        raise ValueError("No illuminated rays")
    image = raster(x, y, e)
    if not image.any():
        raise ValueError("Blank camera")
    optical = CENTER + float(np.average(x, weights=e)) / PITCH
    measured = float(np.average(np.arange(WIDTH), weights=image.sum(axis=0)))
    return image, optical, measured


def record(folder):
    hits = np.genfromtxt(
        folder / "hits.csv", delimiter=",", names=True, dtype=None, encoding="utf8"
    )
    report = []
    for index, angle in enumerate(ANGLES):

        def select(scene, frame, index_angle=angle):
            group = hits[(hits["scene"] == scene) & (hits["frame"] == frame)]
            if not len(group) or not np.all(group["mrad"] == index_angle):
                raise ValueError("Missing or mislabeled frame")
            return capture(group)

        image, optical, camera = select("reuse", index)
        for other in (select("repeat", index), select(f"fresh{index}", 0)):
            np.testing.assert_array_equal(image, other[0])
            np.testing.assert_allclose([optical, camera], other[1:], rtol=0, atol=1e-8)
        predicted = CENTER - 100000 * np.tan(2 * angle / 1000) / PITCH
        if abs(optical - predicted) > 0.01 or abs(camera - optical) > 0.05:
            raise ValueError((index, predicted, optical, camera))
        name = f"{index}.raw"
        (folder / name).write_bytes(image.tobytes())
        report.append(
            {
                "frame": name,
                "mrad": angle,
                "sha256": hashlib.sha256(image.tobytes()).hexdigest(),
                "optical_px": optical,
                "predicted_px": float(predicted),
                "camera_px": camera,
                "camera_error_px": camera - optical,
            }
        )
    if report[0]["sha256"] != report[-1]["sha256"]:
        raise ValueError("Return mismatch")
    (folder / "camera.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    record(Path("build"))
