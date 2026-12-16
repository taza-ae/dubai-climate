"""Turn .github/editions/dubai-climate/notebook.py into notebooks/dubai-climate.ipynb and run it on the local data.

    python scripts/notebook.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, ".github", "editions"))


def main():
    import nbformat
    from nbclient import NotebookClient
    from sync import py_to_ipynb

    nb = py_to_ipynb(os.path.join(ROOT, ".github", "editions", "dubai-climate", "notebook.py"))
    os.environ["DUBAI_CLIMATE_DIR"] = ROOT
    NotebookClient(nb, timeout=300, kernel_name="python3", resources={"metadata": {"path": ROOT}}).execute()
    for cell in nb.cells:               # keep the file stable between runs
        cell.metadata.pop("execution", None)
    os.makedirs(os.path.join(ROOT, "notebooks"), exist_ok=True)
    nbformat.write(nb, os.path.join(ROOT, "notebooks", "dubai-climate.ipynb"))
    print("notebooks/dubai-climate.ipynb")


if __name__ == "__main__":
    main()
