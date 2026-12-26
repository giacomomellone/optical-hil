import runpy

import numpy as np
import pytest

raster = runpy.run_path("tools/camera.py")["raster"]


def test_edges_and_clipping():
    image = raster(np.array([-1600, 0, 1600]), np.zeros(3), np.ones(3))
    assert image[32, 0] == image[32, 32] == 255
    assert image.sum() == 510


def test_invalid_energy():
    with pytest.raises(ValueError):
        raster(np.zeros(1), np.zeros(1), np.array([-1]))
