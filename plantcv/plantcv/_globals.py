# define singletons
import os
import re
import json
import hashlib
import datetime
import nbformat
from nbconvert import PythonExporter
import altair as alt
import pandas as pd
from importlib.metadata import version
from plantcv.plantcv.fatal_error import fatal_error


class Params:
    """Global settings used by PlantCV functions.

    One instance is created when PlantCV is imported and is available as ``pcv.params``. Change its attributes to
    change the settings for all of the functions that are called afterwards. Each parameter is stored as an attribute
    with the same name.

    Parameters
    ----------
    device : int, optional
        Counter of debug steps, used to number the debug image files. Increased automatically (default = 0).
    debug : str or None, optional
        Debug mode: None, "print" to save debug images to files, or "plot" to display them (default = None).
    debug_outdir : str, optional
        Directory where debug images are saved if debug is "print" (default = ".").
    line_thickness : int, optional
        Thickness of the lines drawn on debug images (default = 5).
    line_color : tuple of int, optional
        Color of the line used to draw a single region of interest, in the order (blue, green, red)
        (default = (255, 0, 255)).
    dpi : int, optional
        Resolution of plots in dots per inch (default = 100).
    text_size : float, optional
        Font scale of the text drawn on debug images (default = 0.55).
    text_thickness : int, optional
        Thickness of the text drawn on debug images (default = 2).
    marker_size : int, optional
        Size of the markers drawn on the debug images of ``pcv.transform.warp`` (default = 60).
    color_scale : str, optional
        Name of the matplotlib colormap that ``pcv.color_palette`` takes colors from (default = "gist_rainbow").
    color_sequence : str, optional
        Order of the colors from ``pcv.color_palette``: "sequential" or "random" (default = "sequential").
    sample_label : str, optional
        Sample name that analysis functions use if no label is given. The number of the object is added to it, e.g.
        "default_1" (default = "default").
    saved_color_scale : list or None, optional
        Colors last made by ``pcv.color_palette``. They are used again if the function is called with ``saved=True``
        and the same number of colors (default = None).
    verbose : int, optional
        Amount of messages to print: 0 for no warnings, 1 for warnings, or 2 to include deprecation warnings
        (default = 1).
    unit : str, optional
        Unit of length measurements. This is only a label. Set px_height and px_width to scale the values
        (default = "pixels").
    px_height : float, optional
        Height of a pixel in the given unit (default = 1).
    px_width : float, optional
        Width of a pixel in the given unit (default = 1).
    deltaE : str, optional
        Name of the scikit-image function used to calculate the difference between colors: "deltaE_cie76",
        "deltaE_ciede94", "deltaE_ciede2000", or "deltaE_cmc" (default = "deltaE_ciede2000").
    area_unit : str or None, optional
        Unit of area measurements. This is only a label. If None, it is made from unit: "pixels" stays the same and
        "2" is added to other units, e.g. "mm2" (default = None).

    Attributes
    ----------
    function_args : dict
        Arguments of earlier color card detection calls, stored by function name so that the color difference can be
        calculated again after color correction. Set by PlantCV functions.

    Notes
    -----
    Lengths are multiplied by px_width in every direction, and areas are multiplied by px_width * px_height.

    Examples
    --------
    >>> from plantcv import plantcv as pcv
    >>> pcv.params.debug = "plot"  # doctest: +SKIP
    >>> pcv.params.unit = "mm"  # doctest: +SKIP
    >>> pcv.params.px_width = 0.1  # doctest: +SKIP
    >>> pcv.params.px_height = 0.1  # doctest: +SKIP
    """

    def __init__(self, device=0, debug=None, debug_outdir=".", line_thickness=5,
                 line_color=(255, 0, 255), dpi=100, text_size=0.55,
                 text_thickness=2, marker_size=60, color_scale="gist_rainbow", color_sequence="sequential",
                 sample_label="default", saved_color_scale=None, verbose=1, unit="pixels", px_height=1, px_width=1,
                 deltaE="deltaE_ciede2000", area_unit=None):
        """Initialize parameters."""
        self.device = device
        self.debug = debug
        self.debug_outdir = debug_outdir
        self.line_thickness = line_thickness
        self.line_color = line_color
        self.dpi = dpi
        self.text_size = text_size
        self.text_thickness = text_thickness
        self.marker_size = marker_size
        self.color_scale = color_scale
        self.color_sequence = color_sequence
        self.sample_label = sample_label
        self.saved_color_scale = saved_color_scale
        self.verbose = verbose
        self.unit = unit
        self.px_height = px_height
        self.px_width = px_width
        self.function_args = {}
        self.deltaE = deltaE
        self.area_unit = area_unit


class Outputs:
    """Measurements and metadata collected while a workflow runs.

    One instance is created when PlantCV is imported and is available as ``pcv.outputs``. Analysis functions add their
    measurements to it. Use ``add_observation`` and ``add_metadata`` to add other data, and ``save_results`` to write
    the observations and metadata to a file.

    Attributes
    ----------
    measurements : dict
        Not used by PlantCV functions.
    images : list
        Not used by PlantCV functions.
    observations : dict
        Measurements, stored by sample name and then by variable name. Each one is a dictionary with the keys "trait",
        "method", "scale", "datatype", "value", and "label".
    metadata : dict
        Metadata, stored by term. Each one is a dictionary with the keys "datatype" and "value", where "value" is
        a list that contains the value.

    Examples
    --------
    >>> from plantcv.plantcv import Outputs
    >>> outputs = Outputs()
    >>> outputs.add_observation(sample="plant_1", variable="leaf_count", trait="number of leaves",
    ...                         method="counted by hand", scale="none", datatype=int, value=5, label="none")
    >>> outputs.observations["plant_1"]["leaf_count"]["value"]
    5
    >>> outputs.add_metadata(term="genotype", datatype=str, value="wildtype")
    >>> outputs.metadata["genotype"]["value"]
    ['wildtype']
    """

    def __init__(self):
        self.measurements = {}
        self.images = []
        self.observations = {}
        self.metadata = {}

        # Add a method to clear measurements
    def clear(self):
        """Clear all measurements"""
        self.measurements = {}
        self.images = []
        self.observations = {}
        self.metadata = {}

    # Method to add observation to outputs
    def add_observation(self, sample, variable, trait, method, scale, datatype, value, label):
        """Add an observation to outputs.

        Parameters
        ----------
        sample : str
            Sample name. Used to distinguish between multiple samples.
        variable : str
            A local unique identifier of a variable, e.g. a short name,
            that is a key linking the definitions of variables with observations.
        trait : str
            A name of the trait mapped to an external ontology; if there is no exact mapping, an informative
            description of the trait.
        method : str
            A name of the measurement method mapped to an external ontology; if there is no exact mapping, an
            informative description of the measurement procedure.
        scale : str
            Units of the measurement or scale in which the observations are expressed; if possible, standard
            units and scales should be used and mapped to existing ontologies; in the case of non-standard
            scale a full explanation should be given.
        datatype : type
            The type of data to be stored, e.g. 'int', 'float', 'str', 'list', 'bool', etc.
        value : any
            The data itself.
        label : str or list
            The label for each value (most useful when the data is a frequency table as in hue,
            or other tables).
        """
        # Create an empty dictionary for the sample if it does not exist
        if sample not in self.observations:
            self.observations[sample] = {}

        # Validate that the data type is supported by JSON
        _ = _validate_data_type(value)

        # Save the observation for the sample and variable
        self.observations[sample][variable] = {
            "trait": trait,
            "method": method,
            "scale": scale,
            "datatype": str(datatype),
            "value": value,
            "label": label
        }

    # Method to add metadata instance to outputs
    def add_metadata(self, term, datatype, value):
        """Add a metadata term and value to outputs.

        Parameters
        ----------
        term : str
            Metadata term/name.
        datatype : type
            The type of data to be stored, e.g. 'int', 'float', 'str', 'list', 'bool', etc.
        value : any
            The data itself.
        """
        # Create an empty dictionary for the sample if it does not exist
        if term not in self.metadata:
            self.metadata[term] = {}

        # Validate that the data type is supported by JSON
        _ = _validate_data_type(value)

        # Save the observation for the sample and variable
        self.metadata[term] = {
            "datatype": str(datatype),
            "value": [value]
        }

    def _prepare_csv_metadata(self):
        """Parse metadata into a csv-writeable format
        Returns:
        --------
        metadata_key_list: list,
            list of column names to write to header for metadata
        metadata_val_list: list,
            list of metadata values, multi-value terms having been concatenated to underscore delimited strings
        """
        # Gather any additional metadata
        metadata_key_list = list(self.metadata.keys())
        metadata_val_list = [val["value"] for val in self.metadata.values()]
        # handle multi-value and single-value metadata terms
        metadata_single_val_list = [val[0] for val in metadata_val_list if not isinstance(val[0], list)]
        metadata_single_key_list = [key for key, value in self.metadata.items() if not isinstance(value["value"][0], list)]
        metadata_multi_val_list = ['"' + ",".join(map(str, val[0])) + '"' for val in metadata_val_list if isinstance(val[0],
                                                                                                                     list)]
        metadata_multi_key_list = [key for key, value in self.metadata.items() if isinstance(value["value"][0], list)]
        metadata_key_list = metadata_single_key_list + metadata_multi_key_list
        metadata_val_list = metadata_single_val_list + metadata_multi_val_list
        return metadata_key_list, metadata_val_list

    # Method to save observations to a file
    def save_results(self, filename, outformat="json"):
        """Save results to a file.

        Parameters
        ----------
        filename : str
            Output filename.
        outformat : str
            Output file format ("json" or "csv"). Default is "json".
        """
        # Add current date & time to metadata in UTC format
        run_datetime = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        hash_code = _hash_current_file()
        self.add_metadata(term="run_date", datatype=str, value=run_datetime)
        self.add_metadata(term="plantcv_version", datatype=str, value=version("plantcv"))
        self.add_metadata(term="workflow_hash", datatype=str, value=hash_code)

        if outformat.upper() == "JSON":
            if os.path.isfile(filename):
                with open(filename, 'r') as f:
                    hierarchical_data = json.load(f)
                    hierarchical_data["observations"] = self.observations
                    existing_metadata = hierarchical_data["metadata"]
                    for term in self.metadata:
                        save_term = term
                        if term in existing_metadata:
                            save_term = f"{term}_1"
                        hierarchical_data["metadata"][save_term] = self.metadata[term]
            else:
                hierarchical_data = {"metadata": self.metadata, "observations": self.observations}
            with open(filename, mode='w') as f:
                json.dump(hierarchical_data, f, indent=4)

        elif outformat.upper() == "CSV":
            # Open output CSV file
            with open(filename, "w") as csv_table:
                metadata_key_list, metadata_val_list = self._prepare_csv_metadata()
                # Write the header
                header = metadata_key_list + ["sample", "trait", "value", "label"]
                csv_table.write(",".join(map(str, header)) + "\n")
                # Iterate over data samples
                for sample in self.observations:
                    # Iterate over traits for each sample
                    for var in self.observations[sample]:
                        val = self.observations[sample][var]["value"]
                        # If the data type is a list or tuple we need to unpack the data
                        if isinstance(val, (list, tuple)):
                            # Combine each value with its label
                            for value, label in zip(self.observations[sample][var]["value"],
                                                    self.observations[sample][var]["label"]):
                                # Skip list of tuple data types
                                if not isinstance(value, tuple):
                                    # Save one row per value-label
                                    row = metadata_val_list + [sample, var, value, label]
                                    csv_table.write(",".join(map(str, row)) + "\n")
                        # If the data type is Boolean, store as a numeric 1/0 instead of True/False
                        elif isinstance(val, bool):
                            row = metadata_val_list + [sample, var, int(self.observations[sample][var]["value"]),
                                                       self.observations[sample][var]["label"]]
                            csv_table.write(",".join(map(str, row)) + "\n")
                        # For all other supported data types, save one row per trait
                        # Assumes no unusual data types are present (possibly a bad assumption)
                        else:
                            row = metadata_val_list + [sample, var, self.observations[sample][var]["value"],
                                                       self.observations[sample][var]["label"]]
                            csv_table.write(",".join(map(str, row)) + "\n")

    def plot_dists(self, variable):
        """Plot a distribution of data.
        Parameters
        ----------
        variable : str
            A local unique identifier of a variable, e.g. a short name,

        Returns
        -------
        chart : altair.Chart
            Altair chart object displaying the distribution of the specified variable
            across samples, with faceted rows for each sample and area plot visualization.
        """
        alt.data_transformers.disable_max_rows()
        data = {"sample": [], "value": [], "label": []}
        # Iterate over measurement sample groups
        for sample in self.observations:
            # If the measurement variable is present in the sample
            # And the data type is a list
            if variable in self.observations[sample] and "list" in (self.observations[sample][variable]["datatype"]):
                data["value"] = data["value"] + self.observations[sample][variable]["value"]
                data["label"] = data["label"] + self.observations[sample][variable]["label"]
                data["sample"] = data["sample"] + [sample] * len(self.observations[sample][variable]["value"])
        df = pd.DataFrame(data)
        step = 10
        overlap = 10
        chart = alt.Chart(df, height=step, width=500).mark_area(
            interpolate="monotone", fillOpacity=0.8, stroke='lightgray', strokeWidth=0.5
        ).encode(
            alt.X('label:Q').title('Bin labels'),
            alt.Y('value:Q').axis(None).scale(range=[step, -step * overlap])
        ).facet(
            alt.Row('sample:N').title(None).header(labelAngle=0, labelAlign='left', labelOrient="left")
        ).configure_facet(
            spacing=0,
            columns=1
        ).properties(
            bounds='flush'
        ).configure_title(
            anchor="end"
        ).configure_view(
            stroke=None
        ).configure_axis(
            grid=False
        )
        return chart


def _validate_data_type(data):
    """Validate that the data type is supported by JSON.

    Parameters
    ----------
    data : any
        Data to be validated.

    Returns
    -------
    bool
        True if the data type is supported by JSON.

    Raises
    ------
    ValueError
        If the data type is not supported by JSON.
    """
    # Supported data types
    supported_dtype = ["int", "float", "str", "list", "bool", "tuple", "dict", "NoneType", "numpy.float64"]
    # Supported class types
    class_list = [f"<class '{cls}'>" for cls in supported_dtype]

    # Send an error message if datatype is not supported by json
    if str(type(data)) not in class_list:
        # String list of supported types
        type_list = ', '.join(map(str, supported_dtype))
        fatal_error(f"The Data type {type(data)} is not compatible with JSON! Please use only these: {type_list}!")

    return True


def _hash_current_file():
    """Hash a file if python is running interactively"""
    # check if python is running interactively
    hash_code = None
    import __main__ as main
    py_file_name = getattr(main, "__file__", None)
    # __file__ can name a path that is not a readable script, e.g. "pytest.exe\__main__.py"
    # for a console-script launcher on Windows, so only hash it if it is a file
    in_file = bool(py_file_name) and os.path.isfile(py_file_name)
    in_jupyter = "JPY_SESSION_NAME" in os.environ
    # if in_file then we are in a python script and we'll use it as is
    if in_file:
        with open(py_file_name, "rb") as f:
            hash_code = hashlib.sha256(f.read()).hexdigest()

    # if in_jupyter then we'll convert the ipynb to py
    if in_jupyter:
        ipynb_path = os.environ["JPY_SESSION_NAME"]
        with open(ipynb_path) as fh:
            nb = nbformat.reads(fh.read(), nbformat.NO_CONVERT)
        # ignore changes that should not effect interactive hashing
        # (ie, don't change has based on filename changes to read/save)
        exporter = PythonExporter()
        source, _ = exporter.from_notebook_node(nb)
        pattern = r"|".join(
            [
                r".*?(.*?[.])?readimage\(.*?\)",  # ignore calls to readimage
                r".*?(.*?[.])save_results\(.*?\)|\#\sIn\[[0-9]*\]",  # ignore save_results
                r".*?WorkflowInputs\((\s*.*)?\s*images=\[.*\].*\)?"  # ignore WorkflowInputs images
            ]
        )
        pattern = r".*?(.*?[.])?read_image\(.*?\)|.*?(.*?[.])save_results\(.*?\)|\#\sIn\[[0-9]*\]"
        data = re.sub(pattern, "", source)
        # md5 sum of file
        hash_code = hashlib.sha256(data.encode('utf-8')).hexdigest()

    return hash_code


params = Params()
outputs = Outputs()
