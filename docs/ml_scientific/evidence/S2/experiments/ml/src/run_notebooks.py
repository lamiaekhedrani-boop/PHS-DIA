"""Exécute les notebooks dans l’ordre. Les copies exécutées restent locales."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]


def main():
    output = ROOT / "artifacts/executed"
    output.mkdir(parents=True, exist_ok=True)
    for source in sorted((ROOT / "notebooks").glob("*.ipynb")):
        notebook = nbformat.read(source, as_version=4)
        nbformat.validate(notebook)
        NotebookClient(notebook, kernel_name="python3", startup_timeout=90, timeout=120,
                       resources={"metadata": {"path": str(ROOT)}}).execute()
        nbformat.write(notebook, output / source.name)
        print(f"Exécuté : {source.name}", flush=True)


if __name__ == "__main__":
    main()
