import pytest
import numpy as np
from plantcv.plantcv import shift_img


@pytest.mark.parametrize("side", ["top", "bottom", "left", "right"])
def test_shift_img(side, synthetic_rgb):
    """Test for PlantCV."""
    # Shift within the 100 x 120 image
    shifted = shift_img(img=synthetic_rgb, number=30, side=side)
    assert synthetic_rgb.shape == shifted.shape


def test_shift_img_grayscale(synthetic_gray):
    """Test for PlantCV."""
    shifted = shift_img(img=synthetic_gray, number=30, side="top")
    assert synthetic_gray.shape == shifted.shape


def test_shift_img_bad_input(synthetic_gray):
    """Test for PlantCV."""
    with pytest.raises(RuntimeError):
        _ = shift_img(img=synthetic_gray, number=-30, side="top")


def test_shift_img_bad_side_input(synthetic_gray):
    """Test for PlantCV."""
    with pytest.raises(RuntimeError):
        _ = shift_img(img=synthetic_gray, number=30, side="starboard")


@pytest.mark.parametrize("side", ["top", "bottom", "left", "right"])
def test_shift_img_moves_by_number(side):
    """Test for PlantCV."""
    # Read in test data
    img = np.random.randint(0, 255, (500, 500, 3), dtype=np.uint8)
    row, col = img.shape[0] // 2, img.shape[1] // 2
    marker = np.zeros_like(img)
    marker[row, col] = 255
    shifted = shift_img(img=marker, number=20, side=side)
    ys, xs = np.nonzero(shifted[:, :, 0])
    expected = {"top": (row + 20, col), "bottom": (row - 20, col),
                "left": (row, col + 20), "right": (row, col - 20)}[side]
    assert len(ys) == 1 and (int(ys[0]), int(xs[0])) == expected


@pytest.mark.parametrize("side", ["top", "bottom", "left", "right"])
def test_shift_img_number_equals_dimension_error(side):
    """Test for PlantCV."""
    # Read in test data
    img = np.random.randint(0, 255, (500, 500, 3), dtype=np.uint8)
    number = img.shape[0] if side in ("top", "bottom") else img.shape[1]
    with pytest.raises(RuntimeError):
        _ = shift_img(img=img, number=number, side=side)


def test_shift_img_number_below_dimension():
    """Test for PlantCV."""
    # Read in test data
    img = np.random.randint(0, 255, (500, 500, 3), dtype=np.uint8)
    # The largest valid shift on each axis still returns the input shape
    assert shift_img(img=img, number=img.shape[0] - 1, side="top").shape == img.shape
    assert shift_img(img=img, number=img.shape[1] - 1, side="right").shape == img.shape


def test_shift_img_non_integer_number():
    """Test for PlantCV."""
    # Read in test data
    img = np.random.randint(0, 255, (500, 500, 3), dtype=np.uint8)
    with pytest.raises(RuntimeError):
        _ = shift_img(img=img, number=20.5, side="top")
