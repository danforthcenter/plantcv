import numpy as np
from plantcv.plantcv._globals import outputs
from plantcv.plantcv.transform import gamma_correct


def test_gamma_correct(synthetic_rgb, synthetic_mask):
    """Test for PlantCV."""
    outputs.clear()
    img = synthetic_rgb
    mask = synthetic_mask
    # Test
    gamma_corrected = gamma_correct(img=img, gamma=2, gain=1)
    imgavg = np.average(img)
    correctedavg = np.average(gamma_corrected)
    assert correctedavg != imgavg
    # background is 64, 64, 64
    # fill the plant with 64s and check that everything is 64
    assert (np.unique(np.where(np.expand_dims(mask, -1) > 0,
                               64 * np.ones(gamma_corrected.shape),
                               gamma_corrected)) == [64]).all()
    # plant is 0, 64, 0
    # fill the background with 1s and check unique values
    assert np.unique(np.where(np.expand_dims(mask, -1) == 0,
                              np.ones(gamma_corrected.shape),
                              gamma_corrected)).tolist() == [0, 1, 64]
