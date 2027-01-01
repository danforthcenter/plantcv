from plantcv.parallel import WorkflowInputs, workflow_inputs
import os


def test_workflowinputs():
    """Test for PlantCV."""
    args = WorkflowInputs(images=["vis.png", "nir.png"], names="vis,nir", result="test.txt")
    assert args.vis == "vis.png" and args.nir == "nir.png"


def test_workflow_inputs():
    """Test for PlantCV."""
    import sys
    sys.argv = ["workflow.py", "--names", "vis", "--result", "test.txt", "--other", "otherval", "vis.png",
                "--checkpoint", "true", "--tmpfile", "example_tmp"]
    args = workflow_inputs(*["other"])
    assert args.vis == "vis.png"


def test_workflow_inputs_checkpoint(tmpdir):
    """Test for PlantCV."""
    tmp = tmpdir.mkdir("cache")
    os.chdir(tmp)
    import sys
    sys.argv = ["workflow.py", "--names", "vis", "--result", "test.txt", "--other", "otherval", "vis.png",
                "--checkpoint", "true", "--tmpfile", "example_tmp"]
    args = workflow_inputs(*["other"])
    # Reading args.result completes the checkpoint and is safe to repeat.
    assert args.result == "test.txt"
    assert args.result == "test.txt"
    assert os.path.exists(os.path.join(tmp, "example_tmp_complete"))
