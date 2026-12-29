import numpy as np
import pytest

from tools.camera import predicted_column, raster, select


def test_edges_and_clipping():
    image = raster(np.array([-1600, 0, 1600]), np.zeros(3), np.ones(3))
    assert image[32, 0] == image[32, 32] == 255
    assert image.sum() == 510


def test_invalid_energy():
    with pytest.raises(ValueError):
        raster(np.zeros(1), np.zeros(1), np.array([-1]))


def test_mislabeled_scene():
    hits = np.array(
        [("reuse", 1, -1)], dtype=[("scene", "U10"), ("frame", int), ("mrad", float)]
    )
    with pytest.raises(ValueError, match="expected 1 mrad"):
        select(hits, "reuse", 1, 1)


def test_pitch_sign_and_scale():
    assert predicted_column(1) == pytest.approx(27.5, abs=0.00001)
    assert predicted_column(-1) == pytest.approx(35.5, abs=0.00001)
