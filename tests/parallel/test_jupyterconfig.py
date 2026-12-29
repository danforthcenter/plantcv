import json
import os
import shutil

from plantcv.parallel import JupyterConfig


def test_jupcon_in_notebook(tmpdir):
    """Test for PlantCV."""
    # initialize JupyterConfig
    os.chdir(tmpdir.mkdir("cache"))
    jupcon = JupyterConfig()
    # main.__file__ is the py.test runner, so this check will be false.
    # this makes other testing potentially difficult.
    assert not jupcon.in_notebook()


def test_jupcon_workflow_and_results_setters(tmpdir):
    """Test that explicit workflow and results values are retained."""
    os.chdir(tmpdir.mkdir("cache"))
    jupcon = JupyterConfig()
    jupcon.workflow = "custom_workflow.py"
    jupcon.results = "custom_results"
    assert jupcon.workflow == "custom_workflow.py"
    assert jupcon.results == "custom_results"


def test_jupcon_save_config(parallel_test_data, tmpdir):
    """Test for PlantCV."""
    # initialize JupyterConfig
    os.chdir(tmpdir.mkdir("cache"))
    os.environ["JPY_SESSION_NAME"] = "example.ipynb"
    jupcon = JupyterConfig()
    # force this to act like there is a notebook
    object.__setattr__(jupcon, "in_notebook", lambda: True)
    jupcon.workflow = "custom_workflow.py"
    jupcon.results = "custom_results"
    jupcon.save_config()
    with open(jupcon.config) as config_file:
        saved_config = json.load(config_file)
    os.environ.pop("JPY_SESSION_NAME")
    assert jupcon.in_notebook() and os.path.exists(jupcon.config)
    assert saved_config["workflow"] == "custom_workflow.py"
    assert saved_config["results"] == "custom_results"


def test_import_jupcon_file(parallel_test_data, tmpdir):
    """Test for PlantCV."""
    # Create config instance
    os.chdir(tmpdir.mkdir("cache"))
    os.environ["JPY_SESSION_NAME"] = "example.ipynb"
    jupcon = JupyterConfig()
    # import config file
    jupcon.import_config(config_file=parallel_test_data.workflowconfig_template_file)
    content = vars(jupcon)
    content = {k.strip("_"): v for k, v in content.items()}
    os.environ.pop("JPY_SESSION_NAME")
    assert content["notebook"] == jupcon.notebook


def test_jupcon_inspect_dataset(parallel_test_data, tmpdir):
    """Test for PlantCV."""
    # initialize JupyterConfig
    os.chdir(tmpdir.mkdir("cache"))
    os.environ["JPY_SESSION_NAME"] = "example.ipynb"
    jupcon = JupyterConfig()
    # force this to act like there is a notebook
    object.__setattr__(jupcon, "verbose", False)
    object.__setattr__(jupcon, "in_notebook", lambda: True)
    jupcon.input_dir = parallel_test_data.flat_imgdir
    summary, meta = jupcon.inspect_dataset()
    os.environ.pop("JPY_SESSION_NAME")
    assert len(summary) == 1 and len(meta) == 3


def test_jupcon_notebook2script(parallel_test_data, tmpdir):
    """Test for PlantCV."""
    # initialize JupyterConfig
    os.chdir(tmpdir.mkdir("cache"))
    os.environ["JPY_SESSION_NAME"] = "dummy.ipynb"
    jupcon = JupyterConfig()
    object.__setattr__(jupcon, "in_notebook", lambda: True)
    # Setting the notebook writes the converted script next to it, so use a copy
    jupcon.notebook = shutil.copy(parallel_test_data.jupyternotebook, os.getcwd())
    jupcon.workflow = os.path.join(os.getcwd(), "dummy.py")

    jupcon.notebook2script()
    os.environ.pop("JPY_SESSION_NAME")
    assert os.path.exists(jupcon.workflow) and jupcon.analysis_script


def test_jupcon_run(parallel_test_data, tmpdir):
    """Test for PlantCV."""
    # initialize JupyterConfig
    os.chdir(tmpdir.mkdir("cache"))
    os.environ["JPY_SESSION_NAME"] = "example.ipynb"
    jupcon = JupyterConfig()
    with open("example.py", "w") as f:
        f.write("from plantcv import plantcv as pcv")
    # force this to act like there is a notebook
    object.__setattr__(jupcon, "in_notebook", lambda: True)
    jupcon.notebook = jupcon.find_notebook()
    jupcon.input_dir = parallel_test_data.flat_imgdir
    jupcon.workflow = "example.py"
    jupcon.results = "example.json"
    jupcon.run()
    os.environ.pop("JPY_SESSION_NAME")
    assert os.path.exists(jupcon.results)


def test_jupcon_run_bad_input(parallel_test_data, tmpdir):
    """Test for PlantCV."""
    # initialize JupyterConfig
    os.chdir(tmpdir.mkdir("cache"))
    os.environ["JPY_SESSION_NAME"] = "example.ipynb"
    jupcon = JupyterConfig()
    # force this to act like there is a notebook
    object.__setattr__(jupcon, "in_notebook", lambda: True)
    jupcon.input_dir = parallel_test_data.flat_imgdir
    jupcon.run()
    os.environ.pop("JPY_SESSION_NAME")
    assert not os.path.exists(jupcon.results)
