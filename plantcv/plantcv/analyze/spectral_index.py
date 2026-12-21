"""Analyzes spectral index values of objects in an image."""
import os
import numpy as np
from plantcv.plantcv._globals import outputs
from plantcv.plantcv._globals import params
from plantcv.plantcv._debug import _debug
from plantcv.plantcv.fatal_error import fatal_error
from plantcv.plantcv.warn import warn
from plantcv.plantcv.visualize.histogram import histogram
from plantcv.plantcv._helpers import _iterate_analysis
from plantcv.plantcv.classes import SpectralIndex


def spectral_index(index_img, labeled_mask, n_labels=1, bins=100, min_bin=0, max_bin=1, label=None):
    """Analyze spectral index values of objects in an image.

    Parameters
    ----------
    index_img : plantcv.plantcv.classes.SpectralIndex
        Index image data.
    labeled_mask : numpy.ndarray
        Labeled mask of objects (32-bit).
    n_labels : int, optional
        Total number of expected individual objects. Default is 1.
    bins : int, optional
        Number of histogram bins. Default is 100.
    min_bin : float or str, optional
        Minimum bin value. ``"auto"`` uses the minimum value of the index image. Default is 0.
    max_bin : float or str, optional
        Maximum bin value. ``"auto"`` uses the maximum value of the index image. Default is 1.
    label : str, optional
        Label that modifies the variable name of observations recorded. Default is
        ``plantcv.params.sample_label``.

    Returns
    -------
    altair.FacetChart
        Spectral index histogram plot.
    """
    # Set lable to params.sample_label if None
    if label is None:
        label = params.sample_label

    _ = _iterate_analysis(img=index_img, labeled_mask=labeled_mask, n_labels=n_labels, label=label, function=_analyze_index,
                          **{"bins": bins, "min_bin": min_bin, "max_bin": max_bin})
    index_hist = outputs.plot_dists(variable=f"index_frequencies_{index_img.channel}")
    _debug(visual=index_hist, filename=os.path.join(params.debug_outdir, str(params.device) + "_index_hist.png"))
    return index_hist


def _analyze_index(img, mask, bins=100, min_bin=0, max_bin=1, label=None):
    """Extract hyperspectral index statistics and write observations to the Outputs class.

    Parameters
    ----------
    img : plantcv.plantcv.classes.SpectralIndex
        Spectral index data, usually the output from ``pcv.spectral_index``.
    mask : numpy.ndarray
        Binary mask made from selected contours.
    bins : int, optional
        Number of classes used to divide the spectrum. Default is 100.
    min_bin : float or str, optional
        Minimum bin value. ``"auto"`` uses the minimum value of the index image. Default is 0.
    max_bin : float or str, optional
        Maximum bin value. ``"auto"`` uses the maximum value of the index image. Default is 1.
    label : str, optional
        Label that modifies the variable name of observations recorded.

    Returns
    -------
    plantcv.plantcv.Spectral_data
        The input spectral index image.
    """
    debug = params.debug
    params.debug = None

    if len(np.shape(mask)) > 2 or len(np.unique(mask)) > 2:
        fatal_error("Mask should be a binary image of 0 and nonzero values.")

    if not isinstance(img, SpectralIndex):
        fatal_error("img data should be a SpectralIndex image.")

    # Mask data and collect statistics about pixels within the masked image
    masked_array = img[np.where(mask > 0)]
    masked_array = masked_array[np.isfinite(masked_array)]

    index_mean = np.nanmean(masked_array)
    index_median = np.nanmedian(masked_array)
    index_std = np.nanstd(masked_array)

    # Set starting point and max bin values
    maxval = max_bin
    b = min_bin
    observed_max = 0
    observed_min = 0

    # Calculate observed min and max pixel values of the masked array
    if masked_array.any():
        observed_max = np.nanmax(masked_array)
        observed_min = np.nanmin(masked_array)

    # Auto calculate max_bin if set
    if type(max_bin) is str and (max_bin.upper() == "AUTO"):
        maxval = float(round(observed_max, 8))  # Auto bins will detect maxval to use for calculating labels/bins
    if type(min_bin) is str and (min_bin.upper() == "AUTO"):
        b = float(round(observed_min, 8))  # If bin_min is auto then overwrite starting value

    # Print a warning if observed min/max outside user defined range
    if observed_max > maxval or observed_min < b:
        warn(f"The observed range of pixel values in your masked index provided is [{str(observed_min)}"
             f", {str(observed_max)}] but the user defined range of bins for pixel frequencies is [{str(b)}, "
             f"{str(maxval)}]. Adjust min_bin and max_bin in order to avoid cutting off data being collected.")

    # Calculate histogram
    bin_labels, hist_percent = [], []
    if mask.any():
        _, hist_data = histogram(img, mask=mask, bins=bins, lower_bound=b, upper_bound=maxval,
                                 hist_data=True)
        bin_labels, hist_percent = hist_data["pixel intensity"].tolist(), hist_data["proportion of pixels (%)"].tolist()

    # Restore user debug setting
    params.debug = debug

    outputs.add_observation(sample=label, variable=f"mean_{img.channel}", trait=f"Average {img.channel} reflectance",
                            method="plantcv.plantcv.analyze.spectral_index", scale="reflectance", datatype=float,
                            value=float(index_mean), label="none")

    outputs.add_observation(sample=label, variable=f"med_{img.channel}", trait=f"Median {img.channel} reflectance",
                            method="plantcv.plantcv.analyze.spectral_index", scale="reflectance", datatype=float,
                            value=float(index_median), label="none")

    outputs.add_observation(sample=label, variable=f"std_{img.channel}",
                            trait=f"Standard deviation {img.channel} reflectance",
                            method="plantcv.plantcv.analyze.spectral_index", scale="reflectance", datatype=float,
                            value=float(index_std), label="none")

    outputs.add_observation(sample=label, variable=f"index_frequencies_{img.channel}",
                            trait="index frequencies", method="plantcv.plantcv.analyze.spectral_index", scale="frequency",
                            datatype=list, value=hist_percent, label=bin_labels)
    return img
