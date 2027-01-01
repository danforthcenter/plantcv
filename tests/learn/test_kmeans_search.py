import os
import random
import numpy as np
import pytest
from joblib import load
from plantcv.learn import kmeans_search
from plantcv.plantcv import params
from plantcv.plantcv.color_palette import color_palette
from plantcv.plantcv.kmeans_classifier import predict_kmeans
from plantcv.plantcv.readimage import readimage
from tests import synthetic


@pytest.mark.parametrize("gray", [False, True])
def test_kmeans_search(gray, tmp_path):
    """Test for PlantCV."""
    img = synthetic.two_region_image(gray=gray)
    train_dir = tmp_path / "train"
    synthetic.write_images(train_dir, {"kmeans_train_1.png": np.full_like(img, img[0, 0]),
                                       "kmeans_train_2.png": np.full_like(img, img[0, -1])})
    # The output directory and its parent do not exist yet
    out_dir = tmp_path / "output" / "models"
    params.debug = "print"
    params.debug_outdir = str(tmp_path)
    tiled_img, models = kmeans_search(img=img, img_dir=str(train_dir), k_values=[1, 2], patch_sizes=[3, 4, 5],
                                      out_dir=str(out_dir), prefix="kmeans_train")
    # The debug mode is restored, and the tiled image is the only debug image
    assert params.debug == "print"
    assert len(list(tmp_path.glob("*.png"))) == 1

    grid = [(1, 3), (1, 4), (1, 5), (2, 3), (2, 4), (2, 5)]
    assert list(models) == grid
    assert len(os.listdir(out_dir)) == len(grid)

    # Two rows (k) of three panels (patch size), each the size of the image plus a title strip on top
    height, width = synthetic.TWO_REGION_SHAPE
    panel_height = tiled_img.shape[0] // 2
    assert panel_height > height
    assert tiled_img.shape == (2 * panel_height, 3 * width, 3)

    params.debug = None
    for i, (k, patch_size) in enumerate(grid):
        model_path = str(out_dir / f"kmeans_k{k}_patch{patch_size}.fit")
        channels = 1 if gray else 3
        assert models[(k, patch_size)].cluster_centers_.shape == (k, patch_size * patch_size * channels)
        assert np.array_equal(load(model_path).cluster_centers_, models[(k, patch_size)].cluster_centers_)
        # Each panel shows the prediction of its own model, below a black strip with a white title
        row, col = divmod(i, 3)
        panel = tiled_img[row * panel_height:(row + 1) * panel_height, col * width:(col + 1) * width]
        labeled_img = predict_kmeans(img=img, model_path=model_path, patch_size=patch_size)
        assert len(np.unique(labeled_img)) == k
        assert np.array_equal(panel[-height:], np.array(color_palette(num=k))[labeled_img])
        assert np.array_equal(np.unique(panel[:-height])[[0, -1]], [0, 255])


def test_kmeans_search_same_random_images(tmp_path):
    """Test for PlantCV."""
    # Ten uniform images with different gray values, so a one-cluster model gives away which image it was trained on
    synthetic.write_images(tmp_path, {f"{i}.png": np.full((20, 20), 20 * i, dtype=np.uint8) for i in range(10)})
    # With this seed, consecutive random draws pick different images
    random.seed(0)
    # Saving the models to a directory that already exists is fine
    _, models = kmeans_search(img=synthetic.two_region_image(gray=True), img_dir=str(tmp_path), k_values=[1],
                              patch_sizes=[2, 3, 4], out_dir=str(tmp_path), num_imgs=1)
    # The gray values are whole numbers; averaging patches adds only floating-point error
    trained_on = [np.unique(np.round(model.cluster_centers_)).tolist() for model in models.values()]
    assert len(trained_on[0]) == 1
    assert trained_on == [trained_on[0]] * 3


def test_kmeans_search_spectral(tmp_path):
    """Test for PlantCV."""
    spectral_data = readimage(filename=synthetic.write_envi(outdir=str(tmp_path), filename="envi.raw"), mode="envi")
    tiled_img, models = kmeans_search(img=spectral_data, img_dir=str(tmp_path), k_values=[2], patch_sizes=[1],
                                      out_dir=str(tmp_path / "models"), mode="spectral")
    height, width, bands = synthetic.envi_array().shape
    assert models[(2, 1)].cluster_centers_.shape == (2, bands)
    assert tiled_img.shape[0] > height
    assert tiled_img.shape[1:] == (width, 3)
