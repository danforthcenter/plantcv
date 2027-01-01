import argparse
import os
from shutil import move


class WorkflowInputs:
    """Workflow inputs set by hand while developing a workflow in Jupyter.

    When the notebook is converted to a script that is run in parallel, replace this class with ``workflow_inputs``,
    which reads the inputs from the command line instead.

    Parameters
    ----------
    images : list of str
        Paths of one or more image files.
    names : str
        Comma-delimited names, one for each image and in the same order as images, e.g. "vis,nir".
    result : str
        Name of the output results file.
    outdir : str, optional
        Output directory for saved images (default = ".").
    writeimg : bool, optional
        Whether the workflow should save output images (default = False).
    debug : str or None, optional
        Debug mode: None, "print", or "plot" (default = None).
    **kwargs
        Additional, user-defined workflow inputs. Each one is stored as an attribute with the same name.

    Attributes
    ----------
    result : str
        Name of the output results file.
    outdir : str
        Output directory for saved images.
    writeimg : bool
        Whether the workflow should save output images.
    debug : str or None
        Debug mode.

    Notes
    -----
    Each image path is stored as an attribute named after the lowercase version of its name in names. The images and
    names parameters are not stored themselves.

    Examples
    --------
    >>> from plantcv.parallel import WorkflowInputs
    >>> args = WorkflowInputs(images=["rgb.png", "nir.png"], names="vis,nir", result="results.json")
    >>> args.vis
    'rgb.png'
    """

    def __init__(self, images: list, names: str, result: str, outdir: str = ".", writeimg: bool = False,
                 debug: str = None, **kwargs):
        """Configure input variables for a PlantCV workflow."""
        self.result = result
        self.outdir = outdir
        self.writeimg = writeimg
        self.debug = debug
        self.__dict__.update(kwargs)
        self.__dict__.update(_NameImages(names=names, img_list=images))


def _NameImages(names: str, img_list: list):
    """Pair image names with image file paths.

    Parameters
    ----------
    names = str, a comma-delimited string of unique names.
    img_list = list, a list of image file paths.

    Returns
    -------
    images = dict, a dictionary of name-image file path pairings.
    """
    images = {}
    # Enumerate the list of names split from the input comma-delimited string
    for i, name in enumerate(names.split(",")):
        # Pair each name with the corresponding image file path
        images[name.lower()] = img_list[i]
    return images


class workflow_inputs:
    """Workflow inputs parsed from the command line.

    Used in workflow scripts that are run in parallel, where PlantCV builds the command line of each job. Use
    ``WorkflowInputs`` to set the same inputs by hand in Jupyter.

    Parameters
    ----------
    *other_args : str
        Names of additional, user-defined command-line options. Each one is stored as an attribute with the same
        name, which is a string, or None if the option was not used.

    Attributes
    ----------
    images : list of str
        Paths of the input images.
    names : str
        Comma-delimited names, one for each image and in the same order as images.
    result : str
        Name of the output results file. If checkpointing is on, reading this attribute marks the job as complete.
        Repeated reads return the same value safely.
    checkpoint : str
        Whether checkpointing is on. "true" (upper or lower case) turns it on.
    tmpfile : str
        Path of the temporary results file of the job. The checkpoint files are named after it.
    outdir : str
        Output directory for saved images (default = ".").
    writeimg : bool
        Whether the workflow should save output images (default = False).
    debug : str or None
        Debug mode: None, "print", or "plot" (default = None).

    Notes
    -----
    Each image path is also stored as an attribute named after the lowercase version of its name in names, e.g.
    ``args.image1``.

    If checkpointing is on, a file with the suffix ``_attempt`` is created at initialization and renamed to have the
    suffix ``_complete`` when result is first read.
    """

    def __init__(self, *other_args):
        """Configure input variables"""
        parser = argparse.ArgumentParser(description="PlantCV user workflow.")
        parser.add_argument("images", help="Input image files.", type=str, nargs="+", metavar="IMAGES")
        parser.add_argument("--names", help="A unique name mapped to each input image.", required=True)
        parser.add_argument("--result", help="Output workflow results file.", required=True, dest="_result")
        parser.add_argument("--checkpoint", help="Logical, to Checkpoint or not.", required=True)
        parser.add_argument("--tmpfile", help="Path to results temp file.", required=True)
        parser.add_argument("--outdir", help="Output directory for image files.", default=".")
        parser.add_argument("--writeimg", help="Save output images.", default=False, action="store_true")
        parser.add_argument("--debug", help="Turn on debug, prints/plot intermediate images.",
                            choices=[None, "print", "plot"], default=None)
        # Parse additional user-defined workflow inputs
        for arg in other_args:
            parser.add_argument(f"--{arg}", help="Additional, user-defined workflow input.", required=False)
        args = parser.parse_args()
        for key, value in args.__dict__.items():
            setattr(self, key, value)
        # name images
        images = self._name_images()
        self.__dict__.update(images)
        # start checkpointing if possible
        self.attempt()

    def _name_images(self):
        """Pair image names with image file paths"""
        # initialize new dictionary for image names and paths
        images = {}
        # Enumerate the list of names split from the input comma-delimited string
        for i, name in enumerate(self.names.split(",")):
            # Pair each name with the corresponding image file path
            images[name.lower()] = self.images[i]
        return images

    def attempt(self):
        """Write the attempting checkpoint file"""
        # write the attempt file
        if self.checkpoint.strip().lower() == "true":
            open(os.path.splitext(self.tmpfile)[0] + "_attempt", "w")

    def complete(self):
        """Write the attempting checkpoint file"""
        # delete the _attempted file, write the _completed file
        if self.checkpoint.strip().lower() == "true":
            attempt_file = os.path.splitext(self.tmpfile)[0] + "_attempt"
            complete_file = os.path.splitext(self.tmpfile)[0] + "_complete"
            if os.path.exists(attempt_file):
                move(attempt_file, complete_file)

    @property
    def result(self):
        # rename _attempt file to _complete
        self.complete()
        # once that is done, return hidden version of results
        return self._result

    @result.setter
    def result(self, new):
        self._result = new
