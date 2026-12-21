## Image Classes in PlantCV

Images in PlantCV are stored as NumPy n-dimensional arrays (`ndarray`). There are subclasses of `ndarray` that are used in PlantCV to hold particular kinds of images in certain functions. This functionality is in active development, so many functions still use default `ndarray`.

The available classes are described below, with the main class being `Image`.

### `Image` class

The `Image` class is a subclass of numpy array and a superclass to all other image types in PlantCV. You cannot initialize an `Image` object, but traits of an `Image` are available in the other object classes listed below.

**Attributes**

- `uri` - The uniform resource identifier for the source data, generally a URL or filepath.
- `path` - The path to the source data.
- `basename` - The basename of the source data file.

### `Gray` class

The `Gray` class is a subclass of `Image` that holds a 2 dimensional (single color channel) image.

**Attributes**

- `uri`, `path`, `basename` - see `Image` class.
- `channel` - The name of a color/grayscale channel, for instance "A" from LAB colorspace.

### `SpectralIndex` class

The `SpectralIndex` class is a subclass of `Gray` image that holds a 2-dimensional (single color channel) image calculated from a hyper/multispectral image. The reason to have this separated from `Gray` images is that many spectral indices can have high/lower outlier points in an image that make visualization difficult, so the `SpectralIndex` class has a thumbnail.

**Attributes**

- `uri`, `path`, `basename` - see `Image` class.
- `channel` - See `Gray` class, this will typically be the index name given to [`pcv.spectral_index`](spectral_index.md)

**Methods**

- **thumbnail**()
	- **Arguments**
		- None
  	- **Returns**
    	- rescaled `Gray` image of the `SpectralIndex` data.

!!! note
	Currently these classes are used internally and we do not suggest users to coerce arrays
	to fit these types. As such, these are not exported as part of `plantcv.plantcv`. If you
	wanted to use any of these classes you would need to import them specifically as:
	`from plantcv.plantcv.classes import Gray`
