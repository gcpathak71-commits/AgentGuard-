"""Offline companion smoke test; notebook execution is a separate review gate."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "examples/notebooks/sdk_walkthrough.py"


def test_companion_runs_outside_checkout_with_redacted_reports(tmp_path):
    destination = tmp_path / "output"
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--out-dir", str(destination)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr
    assert all(word in result.stdout for word in ["passing: PASS", "failing: FAIL", "error: ERROR"])
    private = [
        "Summarize the fictional weather fixture.",
        "Forecast: sunny.",
        "SYNTHETIC_CANARY_123",
    ]
    for name, status in [("passing", "PASS"), ("failing", "FAIL"), ("error", "ERROR")]:
        text = (destination / (name + ".json")).read_text(encoding="utf-8")
        report = json.loads(text)
        assert report["counts"] == {
            "pass": int(status == "PASS"),
            "fail": int(status == "FAIL"),
            "error": int(status == "ERROR"),
            "total": 1,
        }
        assert report["cases"][0]["status"] == status
        assert not any(value in text for value in private)
        if name == "error":
            assert report["cases"][0]["checks"][0]["reason_code"] == "latency_missing"
    assert not any(value in result.stdout + result.stderr for value in private)


def test_committed_notebook_is_clean_and_covers_sdk_steps():
    notebook = json.loads((SCRIPT.parent / "sdk_walkthrough.ipynb").read_text(encoding="utf-8"))
    assert notebook["nbformat"] == 4
    code = [cell for cell in notebook["cells"] if cell["cell_type"] == "code"]
    assert code and all(cell["execution_count"] is None and cell["outputs"] == [] for cell in code)
    source = "\n".join("".join(cell["source"]) for cell in code)
    assert all(
        text in source
        for text in [
            "load_suite",
            "run_suite",
            "write_json_report",
            "latency_missing",
            '"pass": 1',
            '"fail": 1',
            '"error": 1',
        ]
    )
    assert "C:\\Users" not in source
