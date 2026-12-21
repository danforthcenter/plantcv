import numpy as np
from tests import synthetic
from plantcv.plantcv import sobel_filter, Objects


def test_sobel_filter(synthetic_gray):
    """Test for PlantCV."""
    sobel_img = sobel_filter(gray_img=synthetic_gray, dx=1, dy=0, ksize=1)
    # make an expectation image, changing dtype to avoid wrapping uint8 range
    gr = synthetic_gray.astype(np.int16)
    expected = np.zeros_like(synthetic_gray)
    expected[:, 1:-1] = np.clip(gr[:, 2:] - gr[:, :-2], 0, 255)
    # Assert that the output image has the dimensions of the input image
    assert sobel_img.dtype == np.uint8
    assert np.array_equal(sobel_img, expected)


def test_sobel_filter_values(synthetic_gray):
    """Test for PlantCV"""
    sobel_img = sobel_filter(gray_img=synthetic_gray, dx=1, dy=0, ksize=1)
    step_small = synthetic.SMALL_OBJECT_GRAY - synthetic.BACKGROUND_GRAY
    step_plant = synthetic.PLANT_GRAY - synthetic.BACKGROUND_GRAY
    assert set(np.unique(np.nonzero(sobel_img)[1])) == {9, 10, 29, 30, 57, 58}
    assert set(np.unique(sobel_img[:, 9:11])) == {0, step_small}
    assert set(np.unique(sobel_img[:, [29, 30, 57, 58]])) == {0, step_plant}


def test_sobel_filter_roi(synthetic_gray):
    """Test for PlantCV."""
    # ROI in the background (rows 20:40, columns 10:30)
    roi_con = [np.array([[[10, 20]], [[10, 39]], [[29, 39]], [[29, 20]]], dtype=np.int32)]
    roi_str = np.array([[[-1, -1, -1, -1]]], dtype=np.int32)
    roi = Objects(contours=[roi_con], hierarchy=[roi_str])
    sobel_img = sobel_filter(gray_img=synthetic_gray, dx=1, dy=0, ksize=1, roi=roi)
    # Assert that the output image has the dimensions of the input image
    assert synthetic_gray.shape == sobel_img.shape
    # check that the image was clipped
    assert np.all(sobel_img[20:39, 10:29] == 0)
    # check that stuff outside the ROI is unchanged
    outside = np.ones(synthetic_gray.shape, dtype=bool)
    outside[20:39, 10:29] = False
    assert np.array_equal(sobel_img[outside], synthetic_gray[outside])
