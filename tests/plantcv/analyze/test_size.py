import cv2
import numpy as np
from plantcv.plantcv import outputs, params
from plantcv.plantcv.analyze import size as analyze_size
from tests import synthetic


def test_size(synthetic_rgb):
    """Test for PlantCV."""
    # Clear previous outputs
    outputs.clear()
    # Plant without the small object, so the longest path runs steeply down the stem
    mask = synthetic.plant_mask(small_object=False)
    _ = analyze_size(img=synthetic_rgb, labeled_mask=mask, n_labels=1)
    obs = outputs.observations["default_1"]
    # Stem (240 px) plus two leaves (280 px each)
    assert int(obs["area"]["value"]) == 800
    assert obs["area"]["label"] == "pixels"
    # Bounding box spans rows and columns 30:90
    assert obs["width"]["value"] == 60
    assert obs["height"]["value"] == 60


def test_size_area_units(synthetic_rgb, synthetic_mask, monkeypatch):
    """Test for PlantCV."""
    # Clear previous outputs
    outputs.clear()
    monkeypatch.setattr(params, "unit", "mm")
    _ = analyze_size(img=synthetic_rgb, labeled_mask=synthetic_mask, n_labels=1)
    obs = outputs.observations["default_1"]
    assert obs["area"]["scale"] == obs["area"]["label"] == "mm2"
    assert obs["convex_hull_area"]["scale"] == obs["convex_hull_area"]["label"] == "mm2"
    assert obs["perimeter"]["label"] == "mm"


def test_size_zero_slope():
    """Test for PlantCV."""
    # Clear previous outputs
    outputs.clear()
    # Create a test image
    img = np.zeros((50, 50, 3), dtype=np.uint8)
    mask = np.zeros((50, 50), dtype=np.uint8)
    obj_contour = np.array([[[10, 10]], [[11, 10]], [[12, 10]], [[13, 10]], [[14, 10]], [[15, 10]], [[16, 10]],
                            [[17, 10]], [[18, 10]], [[19, 10]], [[20, 10]], [[21, 10]], [[22, 10]], [[23, 10]],
                            [[24, 10]], [[25, 10]], [[26, 10]], [[27, 10]], [[28, 10]], [[29, 10]], [[30, 10]],
                            [[31, 10]], [[32, 10]], [[33, 10]], [[34, 10]], [[35, 10]], [[36, 10]], [[37, 10]],
                            [[38, 10]], [[39, 10]], [[38, 10]], [[37, 10]], [[36, 10]], [[35, 10]], [[34, 10]],
                            [[33, 10]], [[32, 10]], [[31, 10]], [[30, 10]], [[29, 10]], [[28, 10]], [[27, 10]],
                            [[26, 10]], [[25, 10]], [[24, 10]], [[23, 10]], [[22, 10]], [[21, 10]], [[20, 10]],
                            [[19, 10]], [[18, 10]], [[17, 10]], [[16, 10]], [[15, 10]], [[14, 10]], [[13, 10]],
                            [[12, 10]], [[11, 10]]], dtype=np.int32)
    mask = cv2.drawContours(mask, obj_contour, -1, (255), thickness=-1)
    _ = analyze_size(img=img, labeled_mask=mask, n_labels=1)
    assert outputs.observations["default_1"]["longest_path"]["value"] == 29.0


def test_size_longest_axis_2d():
    """Test for PlantCV."""
    # Clear previous outputs
    outputs.clear()
    # Create a test image
    img = np.zeros((50, 50, 3), dtype=np.uint8)
    mask = np.zeros((50, 50), dtype=np.uint8)
    obj_contour = np.array([[[45, 1]], [[45, 2]], [[45, 3]], [[45, 4]], [[46, 4]], [[47, 4]], [[48, 4]],
                            [[48, 3]], [[48, 2]], [[48, 1]], [[47, 1]], [[46, 1]], [[1, 1]], [[1, 2]],
                            [[1, 3]], [[1, 4]], [[2, 4]], [[3, 4]], [[4, 4]], [[4, 3]], [[4, 2]],
                            [[4, 1]], [[3, 1]], [[2, 1]]], dtype=np.int32)
    mask = cv2.drawContours(mask, obj_contour, -1, (255), thickness=-1)
    _ = analyze_size(img=img, labeled_mask=mask, n_labels=1)
    assert outputs.observations["default_1"]["longest_path"]["value"] == 47.095647357266465


def test_size_longest_axis_2e():
    """Test for PlantCV."""
    # Clear previous outputs
    outputs.clear()
    # Create a test image
    img = np.zeros((50, 50, 3), dtype=np.uint8)
    mask = np.zeros((50, 50), dtype=np.uint8)
    obj_contour = np.array([[[10, 10]], [[10, 11]], [[10, 12]], [[10, 13]], [[10, 14]], [[11, 14]], [[12, 14]],
                            [[13, 14]], [[14, 14]], [[15, 14]], [[16, 14]], [[17, 14]], [[18, 14]], [[19, 14]],
                            [[20, 14]], [[21, 14]], [[22, 14]], [[23, 14]], [[24, 14]], [[25, 14]], [[26, 14]],
                            [[27, 14]], [[28, 14]], [[29, 14]], [[30, 14]], [[31, 14]], [[32, 14]], [[33, 14]],
                            [[34, 14]], [[35, 14]], [[36, 14]], [[37, 14]], [[38, 14]], [[39, 14]], [[39, 13]],
                            [[39, 12]], [[39, 11]], [[39, 10]], [[38, 10]], [[37, 10]], [[36, 10]], [[35, 10]],
                            [[34, 10]], [[33, 10]], [[32, 10]], [[31, 10]], [[30, 10]], [[29, 10]], [[28, 10]],
                            [[27, 10]], [[26, 10]], [[25, 10]], [[24, 10]], [[23, 10]], [[22, 10]], [[21, 10]],
                            [[20, 10]], [[19, 10]], [[18, 10]], [[17, 10]], [[16, 10]], [[15, 10]], [[14, 10]],
                            [[13, 10]], [[12, 10]], [[11, 10]]], dtype=np.int32)
    mask = cv2.drawContours(mask, obj_contour, -1, (255), thickness=-1)
    _ = analyze_size(img=img, labeled_mask=mask, n_labels=1)
    assert outputs.observations["default_1"]["longest_path"]["value"] == 29.068883707497267


def test_size_small_contour(synthetic_rgb):
    """Test for PlantCV."""
    # Clear previous outputs
    outputs.clear()
    img = synthetic_rgb
    mask = np.zeros(img.shape[:2], dtype=np.uint8)
    obj_contour = [np.array([[[0, 0]], [[0, 1]], [[1, 1]], [[1, 0]]], dtype=np.int32)]
    mask = cv2.drawContours(mask, obj_contour, -1, (255), thickness=-1)
    _ = analyze_size(img=img, labeled_mask=mask, n_labels=1)
    assert outputs.observations["default_1"]["convex_hull_vertices"]["value"] == 0
    assert outputs.observations["default_1"]["object_in_frame"]["value"] == 0


def test_size_empty_mask(synthetic_rgb):
    """Test for PlantCV."""
    mask = np.zeros(np.shape(synthetic_rgb)[0:2], dtype=np.uint8)
    _ = analyze_size(synthetic_rgb, mask)
    assert outputs.observations['default_1']['area']['value'] == 0


def test_size_solidity_range():
    """Test for PlantCV."""
    # Clear previous outputs
    outputs.clear()
    # Create a labeled mask with a small circle (1) and a small star (2)
    mask = np.zeros((100, 100), dtype=np.uint8)
    cv2.circle(mask, (20, 20), 2, 1, thickness=-1)
    star = np.array([[50, 44], [51, 48], [56, 48], [52, 51], [54, 55],
                     [50, 52], [46, 55], [48, 51], [44, 48], [49, 48]], dtype=np.int32)
    cv2.fillPoly(mask, [star], 2)
    # Create a test image
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    _ = analyze_size(img=img, labeled_mask=mask, n_labels=2)
    for obs in outputs.observations.values():
        assert 0 < obs["solidity"]["value"] <= 1.0
