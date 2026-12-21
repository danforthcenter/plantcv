import cv2
import numpy as np
from plantcv.plantcv.transform.clahe import clahe


def test_rgb_clahe(synthetic_rgb):
    """Test for PlantCV"""
    img = synthetic_rgb
    corrected_img = clahe(img)
    assert np.shape(corrected_img) == np.shape(img) and np.sum(corrected_img) != np.sum(img)
    img_lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    cor_lab = cv2.cvtColor(corrected_img, cv2.COLOR_BGR2LAB)
    # A, B channels should not be changed, L should be uniformly larger
    assert (img_lab[:, :, 1] == cor_lab[:, :, 1]).all()
    assert (img_lab[:, :, 2] == cor_lab[:, :, 2]).all()
    assert (img_lab[:, :, 0] < cor_lab[:, :, 0]).all()


def test_gray_clahe(synthetic_gray):
    """Test for PlantCV"""
    img = synthetic_gray
    corrected_img = clahe(img)
    assert np.shape(corrected_img) == np.shape(img) and np.sum(corrected_img) != np.sum(img)
    assert (np.unique(corrected_img)[0:3] - np.unique(img) == [14, 31, 48]).all()
