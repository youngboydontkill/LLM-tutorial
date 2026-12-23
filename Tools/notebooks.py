"""Validate and execute all exercise notebooks in their own Python kernels."""
import argparse
import os
from pathlib import Path
import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
labs = ROOT / "Experiments"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--save", action="store_true", help="Write outputs into exercise copies")
args = parser.parse_args()
os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
if os.name == "nt":
    import asyncio
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
for path in sorted(labs.glob("*.ipynb")):
    nb = nbformat.read(path, as_version=4)
    nbformat.validate(nb)
    client = NotebookClient(nb, timeout=120, kernel_name="python3",
                            resources={"metadata": {"path": str(labs)}})
    client.execute()
    nbformat.validate(nb)
    if args.save:
        nbformat.write(nb, path)
    print("PASS", path.name, sum(c.cell_type == "code" for c in nb.cells), "code cells", flush=True)
