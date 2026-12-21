import re
import os
import numpy as np
from sympy import lambdify
from sympy.parsing.sympy_parser import parse_expr
from plantcv.plantcv._debug import _debug
from plantcv.plantcv._globals import params
from plantcv.plantcv.fatal_error import fatal_error
from plantcv.plantcv.classes import Spectral, Spectral_data, MS_data


_AVAILABLE_DEFAULT_INDICES_ = {
 "ndvi": "(R800 - R670) / (R800 + R670)",
 "gdvi": "R800 - R550",
 "gndvi": "(R800 - R550) / (R800 + R550)",
 "savi": "(1.5 * (R800 - R680)) / (R800 + R680 + 0.5)",
 "pri": "(R531 - R570) / (R531 + R570)",
 "ari": "(1 / R550) - (1 / R700)",
 "ci_rededge": "(R800 / R700) - 1",
 "cri550": "(1 / R510) - (1 / R550)",
 "cri700": "(1 / R510) - (1 / R700)",
 "egi": "2 * (R530 / (R700 + R530 + R460)) - (R460 / (R700 + R530 + R460)) - (R700 / (R700 + R530 + R460))",
 "evi": "(2.5 * (R800 - R670)) / (1 + R800 + (6 * R670) - (7.5 * R480))",
 "gli": "(2 * R530 - R670 - R480) / (2 * R530 + R670 + R480)",
 "sci": "(R700 - R530) / (R700 + R530)",
 "bgr": "R460 / R530",
 "bgi": "(R530 - R460) / (R530 + R460)",
 "mari": "((1 / R550) - (1 / R700)) * R800",
 "mcari": "((R700 - R670) - 0.2 * (R700 - R550)) * (R700 / R670)",
 "mtci": "(R754 - R709) / (R709 - R681)",
 "ndre": "(R790 - R720) / (R790 + R720)",
 "npci": "(R680 - R430) / (R680 + R430)",
 "psnd_chla": "(R800 - R680) / (R800 + R680)",
 "psnd_chlb": "(R800 - R635) / (R800 + R635)",
 "psnd_car": "(R800 - R470) / (R800 + R470)",
 "psri": "(R678 - R500) / R750",
 "pssr_chla": "R800 / R680",
 "pssr_chlb": "R800 / R635",
 "pssr_car": "R800 / R470",
 "rgri": "R670 / R560",
 "rvsi": "((R714 + R752) / 2) - R733",
 "sipi": "(R800 - R445) / (R800 - R680)",
 "sr": "R800 / R670",
 "vari": "(R550 - R670) / (R550 + R670 - R480)",
 "vi_green": "(R550 - R670) / (R550 + R670)",
 "wi": "R900 / R970",
 "ndci": "(R708 - R665) / (R708 + R665)"
}


def spectral_index(img, index, distance=20):
    """do not edit this docstring"""
    # Make a Spectral object
    if isinstance(img, (Spectral_data, MS_data)):
        sp = Spectral(img.array_data, wavelengths=[k for k, _ in img.wavelength_dict.items()])
    elif isinstance(img, np.ndarray):  # NOTE will break if we implement Spectral class fully
        sp = Spectral(img, wavelengths=[460, 530, 700])  # rough BGR wavelength
        img = Spectral_data(array_data=img,
                            max_wavelength=0,
                            min_wavelength=0,
                            max_value=float(np.nanmin(img)),
                            min_value=float(np.nanmin(img)),
                            d_type=np.uint8,
                            wavelength_dict={}, samples=None,
                            lines=None, interleave=None,
                            wavelength_units=None,
                            array_type="color",
                            filename=None, default_bands=None,
                            metadata=None)
        distance = 85
    # set formula
    if index.lower() in _AVAILABLE_DEFAULT_INDICES_:
        formula = _AVAILABLE_DEFAULT_INDICES_[index.lower()]
    else:
        formula = index
    # parse and execute formula
    bad_formula = re.search("[a-zA-QS-Z]", formula)
    if bad_formula:
        fatal_error("Index formula can only contain math operations, numbers, and wavelengths denoted as 'R123' numbers.")
    terms = re.findall("(R[0-9]{3,})", formula)
    values = {k: sp.get_wavelength(int(k.strip("R")),
                                   distance=distance).view(np.ndarray).astype(float) for k in terms}
    new_array = lambdify(list(values), parse_expr(formula, evaluate=False), "numpy")(*values.values())
    # repackage to a Spectral_data object
    new_hsi = _package_index(img, new_array, method=index)

    return new_hsi


spectral_index.__doc__ = f"""
    Parameters
    ----------
    img : plantcv.plantcv.Spectral_data, MS_data, object or numpy array (for some indices)
        Data to calculate index on
    index : str,
        String from available indices or symbolic representation of a formula.
        Available default indices are: {", ".join(_AVAILABLE_DEFAULT_INDICES_.keys())}
        A custom formula should reference wavelengths as "Rnnn", for instance NDVI
            could be calculated by passing "(R800 - R670) / (R800 + R670)".
            The "R" prefix is necessary.
            Currently RGB images are not supported with custom formulae.
    distance : int,
        Maximum acceptable distance between an observed wavelength
        and the wavelength desired by a formula. Defaults to 20.

    Returns
    -------
    new_hsi : plantcv.plantcv.Spectral_data object or plantcv.plantcv.MS_data
        Index image as a Spectral_data or MS_data object
    """


def _package_index(hsi, raw_index, method):
    """Private function to package raw index array
    Parameters:
    -----------
    hsi       = plantcv.plantcv.Spectral_data or plantcv.plantcv.MS_data,
        hyperspectral or multispectral data
    raw_index = numpy.ndarray,
        raw index array
    method    = str,
        index method (e.g. NDVI)

    Returns:
    --------
    index        = plantcv.plantcv.Spectral_data or plantcv.plantcv.MS_data,
        index image as a Spectral_data or MS_data object.
    """
    # Find array min and max values
    obs_max_pixel = float(np.nanmax(raw_index))
    obs_min_pixel = float(np.nanmin(raw_index))
    if isinstance(hsi, (Spectral_data, np.ndarray)):
        index = Spectral_data(array_data=raw_index, max_wavelength=0,
                              min_wavelength=0, max_value=obs_max_pixel,
                              min_value=obs_min_pixel, d_type=np.uint8,
                              wavelength_dict={}, samples=hsi.samples,
                              lines=hsi.lines, interleave=hsi.interleave,
                              wavelength_units=hsi.wavelength_units,
                              array_type="index_" + method.lower(),
                              filename=hsi.filename, default_bands=None,
                              metadata=hsi.metadata)
    elif isinstance(hsi, MS_data):
        index = MS_data(
            array_data=raw_index,
            wavelength_dict={},
            max_wavelength=0, min_wavelength=0,
            filename=hsi.filename,
            metadata=hsi.metadata
        )

    if params.debug:
        _debug(visual=index.pseudo_rgb(),
               filename=os.path.join(params.debug_outdir, f"{params.device}_{method}_index.png"))

    return index
