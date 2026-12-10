"""Run the code in the demo notebook, so it cannot quietly stop working."""

import json
from pathlib import Path

NOTEBOOK = Path(__file__).parent.parent / "notebooks" / "demo.ipynb"


def run_notebook_code(monkeypatch):
    """Run the notebook's code cells in order and return what they define.

    A notebook is made of cells: blocks of text and blocks of code. Here the
    code cells are run as plain Python, without starting Jupyter, which keeps
    the test fast.

    The notebook finds the sample file by a path that starts from its own
    folder, so the code is run from that folder.
    """
    cells = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
    monkeypatch.chdir(NOTEBOOK.parent)

    names = {}
    for cell in cells:
        if cell["cell_type"] == "code":
            exec("".join(cell["source"]), names)
    return names


def test_the_notebook_runs_and_finds_the_days_the_readme_says_it_shows(monkeypatch):
    names = run_notebook_code(monkeypatch)

    # The README says the notebook shows the four days with no sales figure
    # and the five unusual days.
    assert len(names["missing"]) == 4
    assert len(names["unusual"]) == 5
