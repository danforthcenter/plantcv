# Train kmeans models over a grid of k and patch size values and compare the results side by side

import os
import random
import cv2
import numpy as np
from plantcv.plantcv import kmeans_classifier  # module import, since kmeans_classifier itself imports plantcv.learn
from plantcv.plantcv._globals import params
from plantcv.plantcv.color_palette import color_palette
from plantcv.plantcv.visualize.tile import tile
from plantcv.learn.train_kmeans import train_kmeans


def kmeans_search(img, img_dir, k_values, patch_sizes, out_dir="./kmeans_search", prefix="", mode=None,
                  sigma=5, sampling=None, seed=1, num_imgs=0, n_init=10):
    """Trains one kmeans model per combination of k and patch size and tiles their predictions for one image.

    Parameters
    ----------
    img : numpy.ndarray or plantcv.plantcv.classes.Spectral_data
        Image on which to compare the models
    img_dir : str
        Path to directory where training images are stored
    k_values : list of int
        Numbers of clusters to fit, one row of the tiled image each
    patch_sizes : list of int
        Sizes of the NxN neighborhood around each pixel, one column of the tiled image each
    out_dir : str, optional
        Path to directory where the models are saved, by default "./kmeans_search". Created if it does not exist
    prefix : str, optional
        Keyword for target images. Anything in img_dir without the prefix will be skipped, by default ""
    mode : str, optional
        Either None (default) for RGB or grayscale images, or "spectral" for multispectral images
    sigma : numeric, optional
        Gaussian blur sigma used in training, by default 5
    sampling : float, optional
        Fraction of each training image from which patches are identified, by default None (all patches)
    seed : int, optional
        Seed for determinism of the clustering, by default 1
    num_imgs : int, optional
        Number of images to use for training, by default 0 (all images in img_dir with prefix)
    n_init : int, optional
        Number of random initiations tried by MiniBatchKMeans, by default 10

    Returns
    -------
    tuple
        Tiled image of the colored cluster labels (numpy.ndarray) and the fitted models (dict with (k, patch size) keys)
    """
    os.makedirs(out_dir, exist_ok=True)

    # Store and disable debug mode
    debug = params.debug
    params.debug = None

    # train_kmeans draws num_imgs files at random, so rewind to the same state to train every model on the same files
    random_state = random.getstate()

    models = {}
    panels = []
    for k in k_values:
        colors = np.array(color_palette(num=k), dtype=np.uint8)
        for patch_size in patch_sizes:
            model_path = os.path.join(out_dir, f"kmeans_k{k}_patch{patch_size}.fit")
            random.setstate(random_state)
            models[(k, patch_size)] = train_kmeans(img_dir=img_dir, k=k, out_path=model_path, prefix=prefix,
                                                   patch_size=patch_size, mode=mode, sigma=sigma, sampling=sampling,
                                                   seed=seed, num_imgs=num_imgs, n_init=n_init)
            labeled_img = kmeans_classifier.predict_kmeans(img=img, model_path=model_path, patch_size=patch_size,
                                                           mode=mode)
            panels.append(_add_title(colors[labeled_img], title=f"k={k}, patch_size={patch_size}"))

    # Reset debug mode
    params.debug = debug

    # One row per k and one column per patch size
    return tile(images=panels, ncol=len(patch_sizes)), models


def _add_title(img, title):
    """Adds a black strip with a white title above an image.

    Parameters
    ----------
    img : numpy.ndarray
        RGB image
    title : str
        Text to write above the image

    Returns
    -------
    numpy.ndarray
        Image with the title strip on top
    """
    font = {"fontFace": cv2.FONT_HERSHEY_SIMPLEX, "fontScale": params.text_size, "thickness": params.text_thickness}
    (_, text_height), baseline = cv2.getTextSize(text=title, **font)
    # The strip fits the text with a margin of one baseline above, below and to the left
    titled_img = cv2.copyMakeBorder(img, text_height + 3 * baseline, 0, 0, 0, cv2.BORDER_CONSTANT, value=(0, 0, 0))
    return cv2.putText(img=titled_img, text=title, org=(baseline, text_height + baseline), color=(255, 255, 255), **font)
