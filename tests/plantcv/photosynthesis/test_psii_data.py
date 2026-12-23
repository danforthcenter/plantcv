from plantcv.plantcv import PSII_data
from tests import synthetic


def test_psii_data():
    """Test for PlantCV."""
    psii = PSII_data()
    psii.psd = synthetic.psii_dataarray('ojip_dark')
    assert psii.psd.shape == (10, 10, 4, 1)


def test_psii_data_spc_default():
    """Test that the spectral dataset attribute is None until a dataset is stored in it."""
    psii = PSII_data()
    assert psii.spc is None
    assert not hasattr(psii, "spectral")
