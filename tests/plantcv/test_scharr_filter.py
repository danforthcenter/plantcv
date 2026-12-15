import numpy as np
from scipy.ndimage import correlate
from plantcv.plantcv import scharr_filter, Objects


SCHARR_X = np.array([[-3, 0, 3], [-10, 0, 10], [-3, 0, 3]])


def test_scharr_filter(synthetic_gray):
    """Test for PlantCV."""
    scharr_img = scharr_filter(img=synthetic_gray, dx=1, dy=0, scale=1)

    expected = correlate(synthetic_gray.astype(np.int32), SCHARR_X, mode="mirror")
    expected = np.clip(expected, 0, 255).astype(np.uint8)

    assert np.array_equal(scharr_img, expected)
    assert synthetic_gray.shape == scharr_img.shape
