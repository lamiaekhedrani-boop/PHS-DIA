"""Exécute les notebooks de la phase 2 et y conserve les sorties mesurées."""
from pathlib import Path

import nbformat
from nbclient import NotebookClient


AREA = Path(__file__).resolve().parent

for source in sorted((AREA / "notebooks").glob("*.ipynb")):
    notebook = nbformat.read(source, as_version=4)
    NotebookClient(notebook, kernel_name="python3", startup_timeout=90, timeout=120,
                   resources={"metadata": {"path": str(AREA)}}).execute()
    nbformat.validate(notebook)
    nbformat.write(notebook, source)
    print(f"Exécuté {source.name}", flush=True)
