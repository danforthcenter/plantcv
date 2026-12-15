import numpy as np
from plantcv.plantcv.transform import rotate


def test_rotate(synthetic_rgb):
    """Test for PlantCV."""
    img = synthetic_rgb
    rotated = rotate(img=img, rotation_deg=45, crop=True)
    imgavg = np.average(img)
    rotateavg = np.average(rotated)
    assert rotateavg != imgavg
    assert img.shape == rotated.shape
    assert (rotated[49, 59] == (0, 128, 0)).all()
    assert (rotated[0, 0] == (0, 0, 0)).all()


def test_rotate_gray(synthetic_gray):
    """Test for PlantCV."""
    img = synthetic_gray
    rotated = rotate(img=img, rotation_deg=45, crop=False)
    imgavg = np.average(img)
    rotateavg = np.average(rotated)
    assert rotateavg != imgavg
    assert np.max(rotated) == 200
    rotated2 = rotate(img=img, rotation_deg=180, crop=True)
    rotated3 = np.rot90(img, 2)
    assert (rotated2 == rotated3).all()
