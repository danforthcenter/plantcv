## Spectral Index

The `plantcv.spectral_index` function calculates indices from multi-channel image data, 
typically from a hyperspectral datacube, which is a [`Spectral_data` class](Spectral_data.md) instance created while 
reading in with the [pcv.readimage](read_image.md) function with `mode='envi'` or `mode='arcgis'`. RGB images are valid input for certain 
indices. There is also a parameter to allow some flexibility if the required wavelengths are not available for a specific index.

**plantcv.spectral_index**(*img, index, distance=20*)

**returns** calculated index array (instance of [`SpectralIndex` class](image_classes.md)).

- **Parameters:**
    - img      - Hyperspectral, Multispectral, or RGB image. RGB image is only appropriate input for "egi", "gli", "sci", "bgr", and "bgi" modes.
	- index    - string representing a known index or a symbolic formula. Known indices are listed below, with details further down this page. A symbolic formula should reference wavelengths as "Rnnn" where "nnn" is the 3+ digit wavelength number. These formulas can contain any mathematical operations parseable by the [`sympy` package](https://www.sympy.org/en/index.html). 
	- distance - Max distance between a target wavelength and a wavelength to use. Defaults to 20.

!!! note
	Known index list: "ndvi", "gdvi", "dvi", "rdvi", "nli", "endvi", "nnir", "mdd", "gndvi", "savi", "pri", "ari", "ci_rededge", "cri550",
            "cri700", "egi", "evi", "gli", "sci", "bgr", "bgi", "mari", "mcari", "mtci",
            "ndre", "npci", "psnd_chla", "psnd_chlb", "psnd_car", "psri",
            "pssr_chla", "pssr_chlb", "pssr_car", "rgri", "rvsi", "sipi", "sr",
            "vari", "vi_green", "wi", and "ndci".
	Details on the known indices are included below.
    We are adding potential indices as needed by PlantCV community members, however the functions added to PlantCV are 
    shaped in large part by the end users so please post feature requests (including a specific index), questions, 
    and comments on the [GitHub issues page](https://github.com/danforthcenter/plantcv/issues).





### ARI

Calculates the Anthocyanin Reflectance Index using reflectance values ([Gitelson et al., 2001](#references)):

```
ARI = (1 / R550) - (1 / R700) 

```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="ari", distance=20*)

### BGI

Calculates the Blue Green Index ([Zarco-Tejada et al., 2005](#references)):

```
BGI = (G - B) / (G + B)
```

Index range: -1, 1

**plantcv.spectral_index**(*img, index="bgi", distance=40*)


### BGR

Calculates the Blue Green Ratio ([Zarco-Tejada et al., 2005](#references)):

```
BGR = B / G
```

Index range: 0, ∞

**plantcv.spectral_index**(*img, index="bgr", distance=40*)

### CI_REDEDGE

Calculates the Chlorophyll Index Rededge using reflectance values ([Gitelson et al., 2003](#references)):

```
CI_REDEDGE = (R800 / R700) - 1
```

Index range: -1.0, ∞

**plantcv.spectral_index**(*hsi, index="ci_rededge", distance=20*)


### CRI550

Calculates the Carotenoid Reflectance Index 550 using reflectance values ([Gitelson et al., 2002a](#references)):

```
CRI550 = (1 / R510) - (1 / R550)
```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="cri550", distance=20*)

### CRI700

Calculates the Carotenoid Reflectance Index 700 using reflectance values ([Gitelson et al., 2002a](#references)):

```
CRI700 = (1 / R510) - (1 / R700)
```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="cri700", distance=20*)

### DVI

Calculates the Difference Vegetation Index using reflectance values ([Tucker 1979](#references)):

```
DVI = (NIR - RED)
```

Here, we use ~R800 for NIR and ~R670 for RED:

```
DVI = (R800 - R670)
```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="dvi", distance=20*)

### EGI

Calculates the Excess Green Index using RGB values ([Woebbecke et al., 1995](#references)):

```
r = R / (R + G + B)
g = G / (R + G + B)
b = B / (R + G + B)
EGI = 2g - r - b
```
If the input image is hyperspectral, we use ~R700 for RED, ~R530 for GREEN, and ~R460 for BLUE
```
r = R700 / (R700 + R530 + R460)
g = R530 / (R700 + R530 + R460)
b = R460 / (R700 + R530 + R460)
EGI = 2g - r - b
```

Index range: -1, 2

**plantcv.spectral_index**(*img, index="egi", distance=40*)
  
### ENDVI

Calculates the Enhanced Normalized Difference Vegetation Index using reflectance values ([MaxMax](#references)):

```
ENDVI = ((NIR + GREEN) - (2 * BLUE)) / ((NIR + GREEN) + (2 * BLUE))
```

Here, we use ~R800 for NIR, ~R550 for GREEN, and ~R480 for BLUE:

```
ENDVI = ((R800 + R550) - (2 * R480)) / ((R800 + R550) + (2 * R480))
```

Index range: -1.0, 1.0

**plantcv.spectral_index**(*hsi, index="endvi", distance=20*)

### EVI

Calculates the Enhanced Vegetation index using reflectance values ([Huete et al., 1997](#references)):

```
EVI = (2.5 * (NIR - RED)) / (1 + NIR + (6 * RED) - (7.5 * BLUE))
```

Here, we use ~R800 for NIR, ~R670 for RED, and ~R480 for BLUE:

```
EVI = (2.5 * (R800 - R670)) / (1 + R800 + (6 * R670) - (7.5 * R480))
```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="evi", distance=20*)

### GLI

Calculates the Green Leaf index using RGB values ([Louhaichi et al., 2001](#references)):

```
GLI = (2 * GREEN - RED - BLUE) / (2 * GREEN + RED + BLUE)
```

If the input image is hyperspectral, we use ~R670 for RED, ~R530 for GREEN, and ~R480 for BLUE
```
GLI = (2 * R530 - R670 - R480) / (2 * R530 + R670 + R480)
```

Index range: -1, 1

**plantcv.spectral_index**(*img, index="gli", distance=20*)

### GDVI

Calculates the Green Difference Vegetation Index using reflectance values ([Sripada et al., 2006](#references)):

```
GDVI = (NIR - GREEN)
```

Here, we use ~R800 for NIR and ~R550 for GREEN:

```
GDVI = (R800 - R550)
```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="gdvi", distance=20*)

### GNDVI

Calculates the Green Normalized Difference Vegetation Index using reflectance values ([Gitelson et al., 1996](#references)):

```
GNDVI = (NIR - GREEN) / (NIR + GREEN)
```

Here, we use ~R800 for NIR and ~R550 for GREEN:

```
GNDVI = (R800 - R550) / (R800 + R550)
```

Index range: -1.0, 1.0

**plantcv.spectral_index**(*hsi, index="gndvi", distance=20*)

### MARI

Calculates the Modified Anthocyanin Reflectance Index using reflectance values ([Gitelson et al., 2006](#references)):

```
MARI = ((1 / R550) - (1 / R700)) * R800
```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="mari", distance=20*)

### MCARI

Calculates the Modified Chlorophyll Absorption Reflectance Index using reflectance values ([Daughtry et al., 2000](#references)):

```
MCARI = ((R700 - R670) - 0.2 * (R700 - R550)) * (R700 / R670)
```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="mcari", distance=20*)

### MDD

Calculates the Modified Double Difference index using reflectance values ([Lu et al., 2017](#references)):

```
MDD = (NIR - REDEDGE) - (REDEDGE - RED)
```

Here, we use ~R800 for NIR, ~R720 for REDEDGE, and ~R670 for RED:

```
MDD = (R800 - R720) - (R720 - R670)
```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="mdd", distance=20*)

### MTCI

Calculates the MERIS Terrestrial Chlorophyll Index using reflectance values ([Dash and Curran 2004](#references)):

```
MTCI = (R753.75 - R708.75) / (R708.75 - R681.25)
```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="mtci", distance=20*)

### NDCI

Calculates the Normalized Difference Chlorophyll Edge index using reflectance values ([Mishra & Mishra, 2012](#references)):

```
NDCI = (R708 - R665) / (R708 + R665)

```

Index range: -1.0, 1.0

**plantcv.spectral_index**(*hsi, index="ndci", distance=20*)

### NDRE

Calculates the Normalized Difference Red Edge index using reflectance values ([Barnes et al., 2000](#references)):

```
NDRE = (R790 - R720) / (R790 + R720)
```

Index range: -1.0, 1.0

**plantcv.spectral_index**(*hsi, index="ndre", distance=20*)

### NDVI

Calculates the Normalized Difference Vegetation Index using reflectance values ([Rouse et al., 1974](#references)):

```
NDVI = (NIR - RED) / (NIR + RED)
```

Here, we use ~R800 for NIR and ~R670 for RED:

```
NDVI = (R800 - R670) / (R800 + R670)
```

Index range: -1.0, 1.0

**plantcv.spectral_index**(*hsi, index="ndvi", distance=20*)

### NLI

Calculates the Non-Linear Index using reflectance values ([Goel and Qin 1994](#references)):

```
NLI = (NIR^2 - RED) / (NIR^2 + RED)
```

Here, we use ~R800 for NIR and ~R670 for RED:

```
NLI = (R800^2 - R670) / (R800^2 + R670)
```

NIR is squared but RED is not, so NLI values depend on how reflectance is scaled.

Index range: -1.0, 1.0

**plantcv.spectral_index**(*hsi, index="nli", distance=20*)

### NNIR

Calculates the Normalized Near-Infrared index using reflectance values ([Yang et al., 2026](#references)):

```
NNIR = NIR / (NIR + REDEDGE + GREEN)
```

Here, we use ~R800 for NIR, ~R720 for REDEDGE, and ~R550 for GREEN:

```
NNIR = R800 / (R800 + R720 + R550)
```

Index range: 0.0, 1.0

**plantcv.spectral_index**(*hsi, index="nnir", distance=20*)

### NPCI

Calculates the Normalized Pigments Chlorophyll index using reflectance values ([Penuelas et al., 1994](#references)):

```
NPCI = (R680 - R430) / (R680 + R430)
```

Index range: -1.0, 1.0

**plantcv.spectral_index**(*hsi, index="npci", distance=20*)

### PRI

Calculates the Photochemical Reflectance Index using reflectance values ([Penuelas et al., 1995a](#references)):

```
PRI = (R531 - R570) / (R531 + R570)
```

Index range: -1.0, 1.0

**plantcv.spectral_index**(*hsi, index="pri", distance=20*)

### PSND-Chlorophyll a

Calculates the Pigment Specific Normalized Difference for Chlorophyll a using reflectance values 
([Blackburn 1998](#references)):

```
PSND_CHLA = (R800 - R680) / (R800 + R680)
```

Index range: -1.0, 1.0

**plantcv.spectral_index**(*hsi, index="psnd_chla", distance=20*)

### PSND-Chlorophyll b

Calculates the Pigment Specific Normalized Difference for Chlorophyll b using reflectance values 
([Blackburn 1998](#references)):

```
PSND_CHLB = (R800 - R635) / (R800 + R635)
```

Index range: -1.0, 1.0

**plantcv.spectral_index**(*hsi, index="psnd_chlb", distance=20*)

### PSND-Caroteniods

Calculates the Pigment Specific Normalized Difference for Caroteniods using reflectance values 
([Blackburn 1998](#references)):

```
PSND_CAR = (R800 - R470) / (R800 + R470)
```

Index range: -1.0, 1.0

**plantcv.spectral_index**(*hsi, index="psnd_car", distance=20*)

### PSRI

Calculates the Plant Senescence Reflectance Index using reflectance values ([Merzlyak et al., 1999](#references)):

```
PSRI = (R678 - R500) / R750
```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="psri", distance=20*)

### PSSR-Chlorophyll a

Calculates the Pigment Specific Simple Ratio for Chlorophyll a using reflectance values 
([Blackburn 1998](#references)):

```
PSSR_CHLA = R800 / R680
```

Index range: 0.0, ∞

**plantcv.spectral_index**(*hsi, index="pssr_chla", distance=20*)

### PSSR-Chlorophyll b

Calculates the Pigment Specific Simple Ratio for Chlorophyll b using reflectance values 
([Blackburn 1998](#references)):

```
PSSR_CHLB = R800 / R635
```

Index range: 0.0, ∞

**plantcv.spectral_index**(*hsi, index="pssr_chlb", distance=20*)

### PSSR-Caroteniods

Calculates the Pigment Specific Simple Ratio for Caroteniods using reflectance values 
([Blackburn 1998](#references)):

```
PSSR_CAR = R800 / R470
```

Index range: 0.0, ∞

**plantcv.spectral_index**(*hsi, index="pssr_car", distance=20*)

### RDVI

Calculates the Renormalized Difference Vegetation Index using reflectance values ([Roujean and Breon 1995](#references)):

```
RDVI = (NIR - RED) / sqrt(NIR + RED)
```

Here, we use ~R800 for NIR and ~R670 for RED:

```
RDVI = (R800 - R670) / sqrt(R800 + R670)
```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="rdvi", distance=20*)

### RGRI

Calculates the Red:Green Ratio Index for anthocyanin using reflectance values ([Gamon and Surfus 1999](#references)):

```
RGRI = RED / GREEN
```

Here, we use ~R670 for RED and ~R560 for GREEN:

```
RGRI = R670 / R560
```

Index range: 0.0, ∞

**plantcv.spectral_index**(*hsi, index="rgri", distance=20*)

### RVSI

Calculates the Red-Edge Vegetation Stress Index using reflectance values ([Merton and Huntington 1999](#references)):

```
RVSI = ((R714 + R752) / 2) - R733
```

Index range: -1.0, 1.0

**plantcv.spectral_index**(*hsi, index="rvsi", distance=20*)

### SAVI

Calculates the Soil Adjusted Vegetation Index using reflectance values ([Huete 1988](#references)):

```
SAVI = (1.5 * (NIR - RED)) / (NIR + RED + 0.5)
```

Here, we use ~R800 for NIR and ~R680 for RED:

```
SAVI = (1.5 * (R800 - R680)) / (R800 + R680 + 0.5)
```

Index range: -1.2, 1.2

**plantcv.spectral_index**(*hsi, index="savi", distance=20*)

### SCI

Calculates the Soil Color Index ([Mathieu et al., 1998](#references)):

```
SCI = (R - G) / (R + G)
```

Index range: -1, 1

**plantcv.spectral_index**(*img, index="sci", distance=40*)

### SIPI

Calculates the Structure-Independent Pigment Index using reflectance values ([Penuelas et al., 1995b](#references)):

```
SIPI = (NIR - BLUE) / (NIR - RED)
```

Here, we use ~R800 for NIR, ~R445 for BLUE, and ~R680 for RED:

```
SIPI = (R800 - R445) / (R800 - R680)
```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="sipi", distance=20*)

### SR

Calculates the Simple Ratio using reflectance values ([Jordan 1969](#references)):

```
SR = NIR / RED
```

Here, we use ~R800 for NIR and ~R670 for RED:

```
SR = R800 / R670
```

Index range: 0.0, ∞

**plantcv.spectral_index**(*hsi, index="sr", distance=20*)

### VARI

Calculates the Visible Atmospherically Resistant Index using reflectance values ([Gitelson et al., 2002b](#references)):

```
VARI = (GREEN - RED) / (GREEN + RED - BLUE)
```

Here, we use ~R480 for BLUE, ~R550 for GREEN, and ~R670 for RED:

```
VARI = (R550 - R670) / (R550 + R670 - R480)
```

Index range: -∞, ∞

**plantcv.spectral_index**(*hsi, index="vari", distance=20*)

### VI_GREEN

Calculates the Vegetation Index using green bands using reflectance values ([Gitelson et al., 2002b](#references)):

```
VIgreen = (GREEN - RED) / (GREEN + RED)
```

Here, we use ~R550 for GREEN and ~R670 for RED:

```
VIgreen = (R550 - R670) / (R550 + R670)
```

Index range: -1.0, 1.0

**plantcv.spectral_index**(*hsi, index="vi_green", distance=20*)

### WI

Calculates the Water Index using reflectance values ([Penuelas et al., 1997](#references)):

```
WI = R900 / R970
```

Index range: 0.0, ∞

**plantcv.spectral_index**(*hsi, index="wi", distance=20*)

### Examples

```python

from plantcv import plantcv as pcv

# Set global debug behavior to None (default), "print" (to file), 
# or "plot" (Jupyter Notebooks or X11)
pcv.params.debug = "plot"

# Extract NDVI index from the datacube 
array = pcv.spectral_index(hsi=spectral_data, index="ndvi", distance=20)
```

**NDVI array image**

![Screenshot](img/tutorial_images/hyperspectral/NDVI_index.jpg)

**GDVI array image**

![Screenshot](img/tutorial_images/hyperspectral/gdvi.jpg)

**SAVI array image**

![Screenshot](img/tutorial_images/hyperspectral/savi_index.jpg)

**ARI array image**

![Screenshot](img/tutorial_images/hyperspectral/ari_index.jpg)

**NDRE array image**

![Screenshot](img/tutorial_images/hyperspectral/ndre_index.jpg)

**PSND_CHLA array image**

![Screenshot](img/tutorial_images/hyperspectral/psnd_chla_index.jpg)

**PSND_CHLB array image**

![Screenshot](img/tutorial_images/hyperspectral/psnd_chlb_index.jpg)

**WI array image**

![Screenshot](img/tutorial_images/hyperspectral/wbi_index.jpg)

**Source Code:** [Here](https://github.com/danforthcenter/plantcv/blob/main/plantcv/plantcv/spectral_index/spectral_index.py)

### References

Barnes EM, Clarke TR, Richards SE, Colaizzi PD, Haberland J, Kostrzewski M, Waller P, Choi C, Riley E, Thompson T, 
Others. 2000. Coincident detection of crop water stress, nitrogen status and canopy density using ground based 
multispectral data. In: Proceedings of the Fifth International Conference on Precision Agriculture, Bloomington, MN, 
USA. [LINK](https://naldc.nal.usda.gov/download/4190/PDF)

Blackburn GA. 1998. Quantifying chlorophylls and caroteniods at leaf and canopy scales: An evaluation of some 
hyperspectral approaches. Remote Sensing of Environment 66:273–285. DOI: 
[10.1016/S0034-4257(98)00059-5](https://doi.org/10.1016/S0034-4257(98)00059-5).

Daughtry CST, Walthall CL, Kim MS, de Colstoun EB, McMurtrey JE. 2000. Estimating corn leaf chlorophyll concentration 
from leaf and canopy reflectance. Remote Sensing of Environment 74:229–239. DOI: 
[10.1016/S0034-4257(00)00113-9](https://doi.org/10.1016/S0034-4257(00)00113-9).

Dash J, Curran PJ. 2004. The MERIS terrestrial chlorophyll index. International Journal of Remote Sensing 25:5403–5413. 
DOI: [10.1080/0143116042000274015](https://doi.org/10.1080/0143116042000274015).

Gamon JA, Surfus JS. 1999. Assessing leaf pigment content and activity with a reflectometer. The New Phytologist 
143:105–117. DOI: [10.1046/j.1469-8137.1999.00424.x](https://doi.org/10.1046/j.1469-8137.1999.00424.x).

Gitelson AA, Kaufman YJ, & Merzlyak MN. (1996). Use of a green channel in remote sensing of global vegetation from EOS-MODIS. Remote sensing of Environment, 58(3), 289-298. DOI: [10.1016/S0034-4257(96)00072-7](https://doi.org/10.1016/S0034-4257(96)00072-7)

Gitelson AA, Zur Y, Chivkunova OB, Merzlyak MN. 2002a. Assessing carotenoid content in plant leaves with reflectance 
spectroscopy. Photochemistry and Photobiology 75:272–281. DOI: 
[10.1562/0031-8655(2002)0750272ACCIPL2.0.CO2](https://doi.org/10.1562/0031-8655(2002)0750272ACCIPL2.0.CO2).

Gitelson AA, Kaufman YJ, Stark R, Rundquist D. 2002b. Novel algorithms for remote estimation of vegetation fraction. 
Remote Sensing of Environment 80:76–87. DOI: [10.1016/S0034-4257(01)00289-9](https://doi.org/10.1016/S0034-4257(01)00289-9).

Gitelson AA, Viña A, Arkebauer TJ, Rundquist DC, Keydan G, Leavitt B. 2003. Remote estimation of leaf area index and 
green leaf biomass in maize canopies. Geophysical Research Letters 30. DOI: 
[10.1029/2002GL016450](https://doi.org/10.1029/2002GL016450).

Gitelson AA, Keydan GP, Merzlyak MN. 2006. Three-band model for noninvasive estimation of chlorophyll, carotenoids, and 
anthocyanin contents in higher plant leaves. Geophysical Research Letters 33:239. DOI: 
[10.1029/2006GL026457](https://doi.org/10.1029/2006GL026457).

Gitelson AA, Merzlyak MN, Chivkunova OB. 2001. Optical properties and nondestructive estimation of anthocyanin content 
in plant Leaves. Photochemistry and Photobiology 74:38–45. DOI: 
[10.1562/0031-8655(2001)0740038OPANEO2.0.CO2](https://doi.org/10.1562/0031-8655(2001)0740038OPANEO2.0.CO2).

Goel NS, Qin W. 1994. Influences of canopy architecture on relationships between various vegetation indices and LAI and
FPAR: A computer simulation. Remote Sensing Reviews 10:309–347. DOI:
[10.1080/02757259409532252](https://doi.org/10.1080/02757259409532252).

Huete AR. 1988. A soil-adjusted vegetation index (SAVI). Remote Sensing of Environment 25:295–309. 
DOI: [10.1016/0034-4257(88)90106-X](https://doi.org/10.1016/0034-4257(88)90106-X).

Huete AR, HuiQing Liu, van Leeuwen WJD. 1997. The use of vegetation indices in forested regions: issues of linearity 
and saturation. In: IGARSS’97. 1997 IEEE International Geoscience and Remote Sensing Symposium Proceedings. Remote 
Sensing - A Scientific Vision for Sustainable Development. 1966–1968 vol.4. DOI: 
[10.1109/IGARSS.1997.609169](https://doi.org/10.1109/IGARSS.1997.609169).

Jordan CF. 1969. Derivation of leaf-area index from quality of light on the forest floor. Ecology 50:663–666. DOI: 
[10.2307/1936256](https://doi.org/10.2307/1936256).

Louhaichi, M., Borman, M.M., Johnson, D.E., 2001. Spatially Located Platform and Aerial
Photography for Documentation of Grazing Impacts on Wheat. Geocarto International, Volume 16(1), pp. 65–70. DOI: 
[10.1080/10106040108542184](https://doi.org/10.1080/10106040108542184)

Lu J, Miao Y, Shi W, Li J, Yuan F. 2017. Evaluating different approaches to non-destructive nitrogen status diagnosis of
rice using portable RapidSCAN active canopy sensor. Scientific Reports 7:14073. DOI:
[10.1038/s41598-017-14597-1](https://doi.org/10.1038/s41598-017-14597-1).

Mathieu R, Pouget M, Cervelle B, Escadafal R. 1998. Relationships between satellite-based radiometric indices simulated using laboratory reflectance data and typic soil color of an arid environment. Remote Sensing of Environment 66(1):17–28. DOI: https://doi.org/10.1016/S0034-4257(98)00030-3
Zarco-Tejada PJ, Berjón A, López-Lozano R, Miller JR, Martín P, Cachorro V, González MR, de Frutos A. 2005. Assessing vineyard condition with hyperspectral indices: Leaf and canopy reflectance simulation in a row-structured discontinuous canopy. Remote Sensing of Environment 99(3):271–287. ISSN 0034-4257. DOI: [10.1016/j.rse.2005.09.002](https://doi.org/10.1016/j.rse.2005.09.002)

MaxMax (LDP LLC). Enhanced Normalized Difference Vegetation Index.
[LINK](https://maxmax.com/maincamerapage/remote-sensing/enhanced-normalized-difference-vegetation-index).

Merton R, Huntington J. 1999. Early simulation results of the ARIES-1 satellite sensor for multi-temporal vegetation 
research derived from AVIRIS. [LINK](https://aviris.jpl.nasa.gov/proceedings/workshops/99_docs/41.pdf).

Merzlyak MN, Gitelson AA, Chivkunova OB, Rakitin VYU. 1999. Non-destructive optical detection of pigment changes during 
leaf senescence and fruit ripening. Physiologia Plantarum 106:135–141. DOI: 
[10.1034/j.1399-3054.1999.106119.x](https://doi.org/10.1034/j.1399-3054.1999.106119.x).

Mishra, S. and Mishra, D.R., 2012. Normalized difference chlorophyll index: A novel model for remote estimation of chlorophyll-a concentration in turbid productive waters. Remote Sensing of Environment, 117, pp.394-406. DOI: [10.1016/j.rse.2011.10.016](https://doi.org/10.1016/j.rse.2011.10.016)

Penuelas, J., Gamon, J.A., Fredeen, A.L., Merino, J., Field, C.B., 1994. Reflectance
indices associated with physiological changes in nitrogen and water limited
sunflower leaves. Remote Sensing of Environment 48 (2), 135–146. DOI:
[10.1016/0034-4257(94)90136-8](https://doi.org/10.1016/0034-4257(94)90136-8)

Penuelas J, Filella I, Gamon JA. 1995a. Assessment of photosynthetic radiation-use efficiency with spectral reflectance. 
The New Phytologist 131:291–296. DOI: 
[10.1111/j.1469-8137.1995.tb03064.x](https://doi.org/10.1111/j.1469-8137.1995.tb03064.x).

Penuelas J, Baret F, Filella I. 1995b. Semi-empirical indices to assess carotenoids/chlorophyll-a ratio from leaf 
spectral reflectance. Photosynthetica 31:221–230. [LINK](https://www.researchgate.net/publication/229084513_Semi-Empirical_Indices_to_Assess_CarotenoidsChlorophyll-a_Ratio_from_Leaf_Spectral_Reflectance).

Penuelas J, Pinol J, Ogaya R, Filella I. 1997. Estimation of plant water concentration by the reflectance Water Index 
WI (R900/R970). International Journal of Remote Sensing 18:2869–2875. DOI: [10.1080/014311697217396](https://doi.org/10.1080/014311697217396).

Roujean JL, Breon FM. 1995. Estimating PAR absorbed by vegetation from bidirectional reflectance measurements. Remote
Sensing of Environment 51:375–384. DOI:
[10.1016/0034-4257(94)00114-3](https://doi.org/10.1016/0034-4257(94)00114-3).

Rouse JW, Haas RH, Scheel JA, Deering DW. 1974. Monitoring Vegetation Systems in the Great Plains with ERTS. In: 
Freden SC, Mercanti EP, Becker MA eds. Third Earth Resources Technology Satellite-1 Symposium: The Proceedings of a 
Symposium Held by Goddard Space Flight Center at Washington, D.C. on December 10-14, 1973 : Prepared at Goddard Space 
Flight Center. Scientific and Technical Information Office, National Aeronautics and Space Administration, 48–62. 
[LINK](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/19740022592.pdf).

Sripada RP, Heiniger RW, White JG, Meijer AD. 2006. Aerial Color Infrared Photography for Determining Early In-Season 
Nitrogen Requirements in Corn. Agronomy Journal 98:968–977. DOI: 
[10.2134/agronj2005.0200](https://doi.org/10.2134/agronj2005.0200).

Tucker CJ. 1979. Red and photographic infrared linear combinations for monitoring vegetation. Remote Sensing of
Environment 8:127–150. DOI:
[10.1016/0034-4257(79)90013-0](https://doi.org/10.1016/0034-4257(79)90013-0).

Woebbecke DM, Meyer GE, Von Bargen K, Mortensen DA. 1995. Color indices for weed identification under various 
soil, residue, and lighting conditions. Transactions of the ASAE. American Society of Agricultural Engineers 38:259–269.
DOI: [10.13031/2013.27838](https://doi.org/10.13031/2013.27838).

Yang N, Cui D, Lin S, Du C, Wang L, Zhang F, Shi Z, Hou B, Zhu J. 2026. Estimation of the Comprehensive High
Photosynthetic-Efficiency Phenotypic Index in Winter Wheat Based on UAV Multimodal Remote Sensing Data. Plants 15:2674.
DOI: [10.3390/plants15172674](https://doi.org/10.3390/plants15172674).

Zarco-Tejada PJ, Berjón A, López-Lozano R, Miller JR, Martín P, Cachorro V, González MR, de Frutos A. 2005. Assessing vineyard condition with hyperspectral indices: Leaf and canopy reflectance simulation in a row-structured discontinuous canopy. Remote Sensing of Environment 99(3):271–287. ISSN 0034-4257. DOI: [10.1016/j.rse.2005.09.002](https://doi.org/10.1016/j.rse.2005.09.002).
