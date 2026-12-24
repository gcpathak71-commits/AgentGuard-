"""Report privacy and filesystem failure regressions."""

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from agentguard import run_suite
from agentguard.adapters import MockAdapter
from agentguard.evaluators import default_registry
from agentguard.loader import load_suite
from agentguard.reporting import ReportWriteError, write_json_report

ROOT = Path(__file__).resolve().parents[2]


def report():
    return run_suite(load_suite(ROOT / "examples/passing.yaml"), MockAdapter(), default_registry())


def test_report_excludes_raw_fixture_content(tmp_path):
    destination = tmp_path / "nested" / "result.json"
    write_json_report(report(), destination)
    text = destination.read_text(encoding="utf-8")
    for private in (
        "Summarize the fictional weather fixture.",
        "Forecast: sunny.",
        "SYNTHETIC_CANARY_123",
        "weather",
        "read_fixture",
    ):
        assert private not in text
    data = json.loads(text)
    assert data["counts"] == {"pass": 1, "fail": 0, "error": 0, "total": 1}
    assert len(data["cases"][0]["checks"]) == 7
    assert not list(destination.parent.glob(".agentguard-*.tmp"))


def test_report_replaces_existing_file(tmp_path):
    destination = tmp_path / "report.json"
    destination.write_text("old report", encoding="utf-8")
    write_json_report(report(), destination)
    assert json.loads(destination.read_text())["schema_version"] == 1


def test_replace_failure_preserves_previous_report_and_cleans_temp(tmp_path):
    destination = tmp_path / "report.json"
    destination.write_text("previous report", encoding="utf-8")
    with patch(
        "agentguard.reporting.json_report.os.replace", side_effect=PermissionError("PRIVATE")
    ):
        with pytest.raises(ReportWriteError) as error:
            write_json_report(report(), destination)
    assert "PRIVATE" not in str(error.value)
    assert destination.read_text() == "previous report"
    assert not list(tmp_path.glob(".agentguard-*.tmp"))


def test_invalid_parent_is_safe_error(tmp_path):
    parent = tmp_path / "file"
    parent.write_text("keep", encoding="utf-8")
    with pytest.raises(ReportWriteError):
        write_json_report(report(), parent / "report.json")
    assert parent.read_text() == "keep"


def test_custom_evidence_cannot_export_raw_strings_or_keys(tmp_path):
    result = report()
    result.cases[0].checks[0].evidence = {
        "matched": True,
        "count": 2,
        "SYNTHETIC_PRIVATE_KEY": 1,
        "output": "SYNTHETIC_PRIVATE_OUTPUT",
        "limit": "SYNTHETIC_PRIVATE_LIMIT",
        "actual": {"nested": "SYNTHETIC_PRIVATE_NESTED"},
    }
    destination = tmp_path / "report.json"
    write_json_report(result, destination)
    text = destination.read_text()
    assert "SYNTHETIC_PRIVATE" not in text
    assert json.loads(text)["cases"][0]["checks"][0]["evidence"] == {
        "matched": True,
        "count": 2,
    }


def test_nonfinite_serialization_rejected_without_overwrite(tmp_path):
    result = report()
    object.__setattr__(result, "elapsed_ms", float("nan"))
    destination = tmp_path / "report.json"
    destination.write_text("previous", encoding="utf-8")
    with pytest.raises(ReportWriteError):
        write_json_report(result, destination)
    assert destination.read_text() == "previous"
