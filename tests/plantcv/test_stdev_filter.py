import numpy as np
from plantcv.plantcv import stdev_filter, Objects


def test_stdev_filter(synthetic_gray):
    """Test for PlantCV."""
    filter_img = stdev_filter(img=synthetic_gray, ksize=11)
    r, c = 30, 60
    # this slice of the synthetic image steps 50, 200, 50
    # within this window and matches the overall image's traits
    window = synthetic_gray[r - 5:r + 6, c - 5:c + 6].astype(float)
    assert filter_img[r, c] == int(np.std(window))
    assert synthetic_gray.shape == filter_img.shape
