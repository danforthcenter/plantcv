from plantcv.plantcv.spectral_index import available_spectral_indices
from tests import synthetic


def test_available_spectral_indices():
    """Test for PlantCV"""
    img = synthetic.spectral_data()
    img.wavelength_dict = {"100": 1, "200": 2, "300": 3, "400": 4, "500": 5, "600": 6, "700": 7}
    avail = available_spectral_indices(img, distance=50)
    assert len(avail) == 5


def test_available_spectral_indices_rgb():
    """Test for PlantCV"""
    img = synthetic.plant_rgb()
    avail = available_spectral_indices(img, distance=20)
    assert avail == ['egi', 'gli', 'sci', 'bgr', 'bgi', 'rgri', 'vari', 'vi_green']


def test_available_spectral_indices_spectral():
    """Test for PlantCV"""
    img = synthetic.spectral_array()
    img.wavelengths = [100, 200, 300, 400, 500, 600, 700]
    avail = available_spectral_indices(img, distance=50)
    assert len(avail) == 5
