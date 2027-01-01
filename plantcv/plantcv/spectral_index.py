import re
import os
import numpy as np
from sympy import lambdify
from sympy.parsing.sympy_parser import parse_expr
from plantcv.plantcv._debug import _debug
from plantcv.plantcv._globals import params
from plantcv.plantcv.fatal_error import fatal_error
from plantcv.plantcv.classes import SpectralIndex, Spectral, Spectral_data, MS_data

# Nominal wavelengths of color image channels, the BLUE, GREEN, and RED wavelengths used in the indices below
_BGR_WAVELENGTHS_ = [480, 550, 670]

# Band-defined indices use BLUE = 480, GREEN = 550, RED = 670, red edge = 730, NIR = 800
# Narrow-band indices use their published wavelengths
_AVAILABLE_DEFAULT_INDICES_ = {
 "ndvi": "(R800 - R670) / (R800 + R670)",
 "gdvi": "R800 - R550",
 "dvi": "R800 - R670",
 "rdvi": "(R800 - R670) / (R800 + R670) ** 0.5",
 "nli": "(R800 ** 2 - R670) / (R800 ** 2 + R670)",
 "endvi": "(R800 + R550 - 2 * R480) / (R800 + R550 + 2 * R480)",
 "gndvi": "(R800 - R550) / (R800 + R550)",
 "savi": "(1.5 * (R800 - R670)) / (R800 + R670 + 0.5)",
 "pri": "(R531 - R570) / (R531 + R570)",
 "ari": "(1 / R550) - (1 / R700)",
 "ci_rededge": "(R800 / R700) - 1",
 "cri550": "(1 / R510) - (1 / R550)",
 "cri700": "(1 / R510) - (1 / R700)",
 "egi": "2 * (R550 / (R670 + R550 + R480)) - (R480 / (R670 + R550 + R480)) - (R670 / (R670 + R550 + R480))",
 "evi": "(2.5 * (R800 - R670)) / (1 + R800 + (6 * R670) - (7.5 * R480))",
 "gli": "(2 * R550 - R670 - R480) / (2 * R550 + R670 + R480)",
 "sci": "(R670 - R550) / (R670 + R550)",
 "bgr": "R480 / R550",
 "bgi": "(R550 - R480) / (R550 + R480)",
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
    if isinstance(img, Spectral):
        sp = img
    elif isinstance(img, (Spectral_data, MS_data)):
        sp = Spectral(img.array_data, wavelengths=[k for k, _ in img.wavelength_dict.items()])
    elif isinstance(img, np.ndarray):  # NOTE will break if we implement Spectral class fully
        sp = Spectral(img, wavelengths=_BGR_WAVELENGTHS_)  # rough BGR wavelength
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
    bad_formula = re.search("[a-zA-QS-Z]", re.sub(r"\b(sqrt|log)\(", "(", formula))
    if bad_formula:
        fatal_error("Index formula can only contain math operations, numbers, sqrt, log, "
                    "and wavelengths denoted as 'R123' numbers.")
    terms = re.findall("(R[0-9]{3,})", formula)
    values = {k: sp.get_wavelength(int(k.strip("R")),
                                   distance=distance).view(np.ndarray).astype(float) for k in terms}
    new_array = lambdify(list(values), parse_expr(formula, evaluate=False), "numpy")(*values.values())
    # repackage to a SpectralIndex object
    gray = SpectralIndex(new_array, uri=None, channel=index)

    if params.debug:
        _debug(visual=gray.thumbnail(), filename=os.path.join(params.debug_outdir, f"{params.device}_{index}_index.png"))

    return gray


spectral_index.__doc__ = f"""
    Parameters
    ----------
    img : plantcv.plantcv.Spectral_data, plantcv.plantcv.MS_data, plantcv.plantcv.classes.Spectral, numpy.ndarray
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
    new_hsi : plantcv.plantcv.classes.SpectralIndex
        Index image as a SpectralIndex object
    """


def available_spectral_indices(img, distance=20):
    """
    List available spectral indices

    Parameters
    ----------
    img : plantcv.plantcv.Spectral_data, plantcv.plantcv.MS_data, plantcv.plantcv.classes.Spectral, numpy.ndarray
        Data to calculate index on
    distance : int,
        Acceptable distance from a collected wavelength to the desired wavelength in a formula.

    Returns
    -------
    new_hsi : plantcv.plantcv.Spectral_data object or plantcv.plantcv.MS_data
        Index image as a Spectral_data or MS_data object
    """
    available_wavelengths = []
    if isinstance(img, (Spectral_data, MS_data)):
        available_wavelengths = [k for k, _ in img.wavelength_dict.items()]
    elif isinstance(img, Spectral):
        available_wavelengths = img.wavelengths
    elif isinstance(img, np.ndarray) and img.shape[-1] == 3:  # NOTE Color images
        available_wavelengths = _BGR_WAVELENGTHS_

    available_indices = []

    for name, formula in _AVAILABLE_DEFAULT_INDICES_.items():
        terms = re.findall("(R[0-9]{3,})", formula)
        required_wavelengths = [int(k.strip("R")) for k in terms]
        wave_found = []
        for wv in required_wavelengths:
            distances = np.abs(np.asarray(available_wavelengths, dtype=float) - wv)
            if any(distances < distance):
                wave_found.append(True)
            else:
                wave_found.append(False)
        if all(wave_found):
            available_indices.append(name)

    return available_indices
