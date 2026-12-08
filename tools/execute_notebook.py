"""Execute and sanitize the companion Jupyter notebook in-place.

Runs ``notebooks/disaster_analysis.ipynb`` using the active Python interpreter
without requiring a pre-registered machine-specific Jupyter kernel, and strips
local execution metadata for clean Git diffs.
"""

from __future__ import annotations

from pathlib import Path
import sys

from jupyter_client import KernelManager
from nbclient import NotebookClient
import nbformat

ROOT: Path = Path(__file__).resolve().parents[1]


def execute_notebook(notebook_path: Path | None = None) -> None:
    """Execute a Jupyter notebook and strip machine-specific cell metadata.

    Args:
        notebook_path: Path to the ``.ipynb`` file to execute. Defaults to
            ``<repo>/notebooks/disaster_analysis.ipynb``.
    """
    path = notebook_path or (ROOT / "notebooks/disaster_analysis.ipynb")
    nb = nbformat.read(path, as_version=4)
    km = KernelManager(kernel_name="python3")
    # Use the invoking interpreter rather than a machine-specific registered kernel.
    km.kernel_spec.argv = [
        sys.executable,
        "-m",
        "ipykernel_launcher",
        "-f",
        "{connection_file}",
    ]
    client = NotebookClient(
        nb,
        km=km,
        timeout=180,
        resources={"metadata": {"path": str(ROOT)}},
    )
    try:
        client.execute()
    finally:
        if km.has_kernel:
            km.shutdown_kernel(now=True)

    for cell in nb.cells:
        cell.metadata = {}
    nb.metadata = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "version": ".".join(map(str, sys.version_info[:3])),
        },
    }
    nbformat.validate(nb)
    nbformat.write(nb, path)
    print("Notebook executed and validated; local execution metadata removed.")


if __name__ == "__main__":
    execute_notebook()
