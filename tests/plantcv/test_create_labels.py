import numpy as np
from plantcv.plantcv.create_labels import create_labels
from plantcv.plantcv.classes import Objects
from plantcv.plantcv._globals import params
from plantcv.plantcv.roi.roi_methods import rectangle
from tests import synthetic


def test_create_labels(synthetic_mask):
    """Test for PlantCV."""
    # ROI traced around the plant only
    cnt, cnt_str = synthetic.find_contours(synthetic.plant_mask(small_object=False))
    cnt_Obj = Objects(contours=[cnt], hierarchy=[cnt_str])
    masks, num = create_labels(mask=synthetic_mask, rois=cnt_Obj, roi_type="partial")
    assert np.unique(masks).size == (num + 1)
    # One ROI; only the 800 px plant overlaps it, so the small object is not labeled
    assert num == 1
    assert np.count_nonzero(masks) == 800


def test_create_labels_multi():
    """Test for PlantCV."""
    mask = synthetic.two_plants_mask()
    # ROI traced around both plants
    cnt, cnt_str = synthetic.find_contours(mask)
    cnt_Obj = Objects(contours=[cnt], hierarchy=[cnt_str])
    mask, num = create_labels(mask=mask, rois=cnt_Obj, roi_type="partial")
    assert np.unique(mask).size == (num + 1)
    # One ROI overlapping both 441 px disks
    assert num == 1
    assert np.count_nonzero(mask) == 2 * 441


def test_create_labels_no_roi(synthetic_mask):
    """Test for PlantCV."""
    _, num = create_labels(mask=synthetic_mask)
    # Plant and small object
    assert num == 2


def test_create_labels_debug(synthetic_mask):
    """Test for PlantCV."""
    params.debug = "plot"
    _, num = create_labels(mask=synthetic_mask)
    params.debug = None
    # Plant and small object
    assert num == 2


def _row_of_rois(img, xs, width):
    """One rectangular ROI per x position, all the full height of the image."""
    rois = Objects()
    for x in xs:
        roi = rectangle(img=img, x=x, y=0, h=img.shape[0], w=width)
        rois.append(roi.contours[0], roi.hierarchy[0])
    return rois


def test_create_labels_rois_one_object_each():
    """Test for PlantCV."""
    sq = synthetic.squares_mask()
    rois = _row_of_rois(sq, xs=(10, 30, 60, 100, 130), width=20)
    labeled, num = create_labels(mask=sq, rois=rois, roi_type="partial")
    assert num == 5
    assert np.issubdtype(labeled.dtype, np.integer)
    assert np.unique(labeled).tolist() == [0, 1, 2, 3, 4, 5]


def test_create_labels_object_in_two_rois():
    """Test for PlantCV."""
    sq = synthetic.squares_mask()
    rois = _row_of_rois(sq, xs=(0, 40, 80), width=40)
    _, num = create_labels(mask=sq, rois=rois, roi_type="partial")
    assert num == 3
