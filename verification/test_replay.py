import hashlib

import pytest

from tools.replay import expected_counts, verify_measurement

FRAME = bytes([1]) * 4096
ROW = {"frame": "0.raw", "camera_px": 31.5, "sha256": hashlib.sha256(FRAME).hexdigest()}
READING = {"frame": "0.raw", "cycles": 14, "x": 8064}


def test_uniform_frame():
    assert verify_measurement(ROW, READING, FRAME)["rtl_error_lsb"] == 0


@pytest.mark.parametrize(
    "change", [{"frame": "wrong.raw"}, {"cycles": 15}, {"x": 8065}]
)
def test_bad_result(change):
    with pytest.raises(ValueError, match="0.raw"):
        verify_measurement(ROW, READING | change, FRAME)


def test_damaged_image():
    with pytest.raises(ValueError, match="checksum"):
        verify_measurement(ROW, READING, bytes(4096))
    with pytest.raises(ValueError, match="4096"):
        expected_counts(FRAME[:-1])
