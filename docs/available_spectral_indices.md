## Available Spectral Indices

Sometimes users may want to know which [spectral indices](spectral_index.md) are possible to calculate from an image with a given distance. While we recommend only using a given spectral index if you have a biological rationale for why that index is appropriate and relevant to your hypothesis this is still a valid approach to understand options with a given image.

**plantcv.available_spectral_indices**(*img, distance=20*)

**returns** List of available indices, see list of defaults in [pcv.spectral_index](spectral_index.md)

- **Parameters:**
    - img      - Hyperspectral, Multispectral, or RGB image.
	- distance - Max distance between a target wavelength and a wavelength to use. Defaults to 20.

### Examples

```python

from plantcv import plantcv as pcv

available = pcv.available_spectral_indices(img, distance=20)
```

**Source Code:** [Here](https://github.com/danforthcenter/plantcv/blob/main/plantcv/plantcv/spectral_index/spectral_index.py)
