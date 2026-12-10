from plantcv.plantcv.spectral_indices.known_indices import (ndvi, gdvi, gndvi, savi, pri, ari, ci_rededge, cri550,
                                                            cri700, egi, evi, gli, sci, bgr, bgi, mari, mcari, mtci,
                                                            ndre, npci, psnd_chla, psnd_chlb, psnd_car, psri,
                                                            pssr_chla, pssr_chlb, pssr_car, rgri, rvsi, sipi, sr,
                                                            vari, vi_green, wi, ndci, _package_index)
from plantcv.plantcv.classes import Spectral
from plantcv.plantcv.fatal_error import fatal_error
from sympy.parsing.sympy_parser import parse_expr
import re


_AVAILABLE_DEFAULT_INDICES_ = {
 "ndvi": ndvi,
 "gdvi": gdvi,
 "gndvi": gndvi,
 "savi": savi,
 "pri": pri,
 "ari": ari,
 "ci_rededge": ci_rededge,
 "cri550": cri550,
 "cri700": cri700,
 "egi": egi,
 "evi": evi,
 "gli": gli,
 "sci": sci,
 "bgr": bgr,
 "bgi": bgi,
 "mari": mari,
 "mcari": mcari,
 "mtci": mtci,
 "ndre": ndre,
 "npci": npci,
 "psnd_chla": psnd_chla,
 "psnd_chlb": psnd_chlb,
 "psnd_car": psnd_car,
 "psri": psri,
 "pssr_chla": pssr_chla,
 "pssr_chlb": pssr_chlb,
 "pssr_car": pssr_car,
 "rgri": rgri,
 "rvsi": rvsi,
 "sipi": sipi,
 "sr": sr,
 "vari": vari,
 "vi_green": vi_green,
 "wi": wi,
 "ndci": ndci
}


def spectral_index(img, index, distance=20):
    """
    Parameters
    ----------
    img : plantcv.plantcv.Spectral_data, MS_data, object or numpy array (for some indices)
        Data to calculate index on
    index : str,
        String from available indices or symbolic representation of a formula.
        Available default indices are "ndvi", "gdvi", "gndvi", "savi", "pri", "ari", "ci_rededge", "cri550",
            "cri700", "egi", "evi", "gli", "sci", "bgr", "bgi", "mari", "mcari", "mtci",
            "ndre", "npci", "psnd_chla", "psnd_chlb", "psnd_car", "psri",
            "pssr_chla", "pssr_chlb", "pssr_car", "rgri", "rvsi", "sipi", "sr",
            "vari", "vi_green", "wi", "ndci"
        A custom formula should reference wavelengths as "Rnnn", for instance NDVI
            could be calculated by passing "(R800 - R670) / (R800 + R670)".
            The "R" prefix is necessary.
            Currently RGB images are not supported with custom formulae.

    Returns
    -------
    new_hsi : plantcv.plantcv.Spectral_data object or plantcv.plantcv.MS_data
        Index image as a Spectral_data or MS_data object
    """
    if index.lower() in _AVAILABLE_DEFAULT_INDICES_:
        new_hsi = _AVAILABLE_DEFAULT_INDICES_[index.lower()](img, distance)
    else:
        formula = index
        # Make a Spectral object, mainly for the get_wavelength method
        sp = Spectral(img.array_data, wavelengths=[k for k, _ in img.wavelength_dict.items()])
        bad_formula = re.search("[a-zA-QS-Z]", formula)
        if bad_formula:
            fatal_error("Index formula can only contain math operations, numbers, and wavelengths denoted as 'R123' numbers.")
        terms = re.findall("(R[0-9]{3,})", formula)
        values = {k: sp.get_wavelength(int(k.strip("R")), distance=distance) for k in terms}
        new_array = parse_expr(formula, local_dict=values)
        # repackage to a Spectral_data object
        new_hsi = _package_index(img, new_array, method=formula)
    return new_hsi
