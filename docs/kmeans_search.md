## Kmeans clustering parameter search

This function trains one patch-based kmeans cluster model for every combination of the given k and patch size values, uses each model to classify regions of a test image, and tiles the results so that they can be compared all at once. The test and training images may be in grayscale, RGB, or multispectral image format.

**plantcv.learn.kmeans_search**(*img, img_dir, k_values, patch_sizes, out_dir="./kmeans_search", prefix="", mode=None, sigma=5, sampling=None, seed=1, num_imgs=0, n_init=10*)

**returns** Tiled image of the colored cluster labels, dictionary of the fitted models

- **Parameters:**
    - img = Image on which to compare the models
    - img_dir = Path to directory where training images are stored
    - k_values = List of the numbers of clusters to fit. Each one is a row of the tiled image
    - patch_sizes = List of the sizes of the NxN neighborhood around each pixel. Each one is a column of the tiled image
    - out_dir = Path to directory where the models are saved, one file per combination. It is created if it does not exist
    - prefix = Keyword for target images. Anything in img_dir without the prefix will be skipped
    - mode = Either None (default) for RGB or grayscale image input or "spectral" for multispectral images
    - sigma = Gaussian blur sigma. Denotes severity of gaussian blur performed before patch identification in training
    - sampling = Fraction of image from which patches are identified
    - seed = Seed for determinism of the clustering
    - num_imgs = Number of images to use for training. Default is all of them in img_dir with prefix. The same images are used for every model
    - n_init = Number of random initiations tried by MiniBatchKMeans. The algorithm is run on the best one

- **Context:**
    - Used to choose the k and patch size to use with [`pcv.predict_kmeans` and `pcv.mask_kmeans`](kmeans_classifier.md). The other training parameters are described in [`pcv.learn.train_kmeans`](train_kmeans.md), which this function calls for each combination.
    - The models are saved in `out_dir` as `kmeans_k<k>_patch<patch size>.fit`, so the chosen one can be used without training it again. A model that is already there with the same name is overwritten. The models are also returned in a dictionary with `(k, patch size)` keys.
    - Clusters are numbered independently in each model, so the same color in two panels does not mean the same cluster.
    - The size of the panel titles is set with `pcv.params.text_size` and `pcv.params.text_thickness`.
    - Every combination trains a new model, so start with a few values, or with fewer images (`num_imgs`), when the training set is large.

- **Example use:**
    - Below

**Input image**

![Screenshot](img/documentation_images/kmeans_clustering/leaf_example.png)

```python

from plantcv import plantcv as pcv
from plantcv import learn

# Set global debug behavior to None (default), "print" (to file), or "plot" (Jupyter Notebooks or X11)
pcv.params.debug = "plot"

# Make the panel titles larger
pcv.params.text_size = 2
pcv.params.text_thickness = 4

# Read the image used to compare the models
img, path, filename = pcv.readimage(filename="./leaf_images/leaf_example.png")

# Train and compare 6 models: 3, 5, and 8 clusters, each with patch sizes of 4 and 10
tiled_img, models = learn.kmeans_search(img=img, img_dir="./leaf_images", k_values=[3, 5, 8],
                                        patch_sizes=[4, 10], out_dir="./leaf_models")

# Use the model with 8 clusters and a patch size of 4
labeled_img = pcv.predict_kmeans(img=img, model_path="./leaf_models/kmeans_k8_patch4.fit", patch_size=4)

```

**Tiled image**

![Screenshot](img/documentation_images/kmeans_clustering/kmeans_search_output.png)

**Source Code:** [Here](https://github.com/danforthcenter/plantcv/blob/main/plantcv/learn/kmeans_search.py)
