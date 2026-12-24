"""Optional notebook review: requires nbclient, nbformat and ipykernel, not core CI."""

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
py = Path(sys.executable)
with tempfile.TemporaryDirectory(prefix="ag09-kernel-") as folder:
    prefix = Path(folder)
    subprocess.run(
        [
            str(py),
            "-m",
            "ipykernel",
            "install",
            "--prefix",
            str(prefix),
            "--name",
            "ag09-review",
            "--display-name",
            "AG09 review",
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    os.environ["JUPYTER_PATH"] = str(prefix / "share/jupyter")
    import nbformat
    from nbclient import NotebookClient

    source = root / "examples/notebooks/sdk_walkthrough.ipynb"
    notebook = nbformat.read(source, as_version=4)
    nbformat.validate(notebook)
    started = time.perf_counter()
    client = NotebookClient(
        notebook,
        timeout=120,
        kernel_name="ag09-review",
        resources={"metadata": {"path": str(source.parent)}},
        allow_errors=False,
    )
    executed = client.execute()
    code = [c for c in executed.cells if c.cell_type == "code"]
    assert len(code) == 5 and all(c.execution_count is not None for c in code)
    assert not any(o.output_type == "error" for c in code for o in c.outputs)
    for name, status in [("passing", "PASS"), ("failing", "FAIL"), ("error", "ERROR")]:
        text = (root / "reports/notebook" / (name + ".json")).read_text(encoding="utf-8")
        assert json.loads(text)["cases"][0]["status"] == status
        assert not any(v in text for v in ["Forecast: sunny.", "SYNTHETIC_CANARY_123"])
    clean = nbformat.read(source, as_version=4)
    assert all(
        c.execution_count is None and c.outputs == [] for c in clean.cells if c.cell_type == "code"
    )
    summary = {
        "notebook_execution": "PASS",
        "code_cells_executed": len(code),
        "kernel": "fresh ipykernel in isolated temporary kernelspec",
        "cwd": "examples/notebooks",
        "seconds": round(time.perf_counter() - started, 2),
        "source_outputs_cleared": True,
    }
    out = root / "reports"
    out.mkdir(exist_ok=True)
    (out / "AG-09-notebook-execution.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary), flush=True)
