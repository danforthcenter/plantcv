import pytest
import numpy as np
from plantcv.plantcv._globals import params
from plantcv.plantcv.spectral_index import available_spectral_indices, _AVAILABLE_DEFAULT_INDICES_
from tests import synthetic

def test_available_spectral_indices():
    """Test for PlantCV"""
    img = synthetic.spectral_data()
    img.wavelength_dict = {"100": 1, "200": 2, "300": 3, "400": 4, "500": 5, "600": 6, "700": 7}
    avail = available_spectral_indices(img, distance=50)
    assert len(avail) == 10


def test_available_spectral_indices_rgb():
    """Test for PlantCV"""
    img = synthetic.plant_rgb()
    avail = available_spectral_indices(img, distance=20)
    assert avail == ['egi', 'sci', 'bgr', 'bgi']
