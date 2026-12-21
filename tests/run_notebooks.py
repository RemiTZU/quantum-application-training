"""Run the two source notebooks without saving outputs or changing their files."""
from pathlib import Path

import nbformat
from nbclient import NotebookClient

folder = Path(__file__).resolve().parents[1] / "notebooks" / "finance"
files = sorted(folder.glob("*.ipynb"))
assert len(files) == 2
for path in files:
    doc = nbformat.read(path, as_version=4)
    nbformat.validate(doc)
    NotebookClient(
        doc, timeout=240, kernel_name="python3",
        resources={"metadata": {"path": str(folder)}},
    ).execute()
    cells = [c for c in doc.cells if c.cell_type == "code"]
    assert all(c.execution_count is not None for c in cells)
    images = sum("image/png" in out.get("data", {}) for c in cells for out in c.outputs)
    assert images >= 8
    print(f"{path.name} passed with {len(cells)} code cells and {images} static charts")
