"""Report integrity regressions found during integration review."""

import pytest
from pydantic import ValidationError

from agentguard import SuiteReport, load_suite, run_suite
from agentguard.reporting import ReportWriteError, write_json_report


def payload():
    return {
        "suite_name": "safe",
        "runner_version": "0.1.0",
        "elapsed_ms": 0.0,
        "counts": {"pass": 1, "fail": 0, "error": 0, "total": 1},
        "cases": [
            {
                "case_id": "one",
                "status": "PASS",
                "checks": [
                    {
                        "check_id": "answer",
                        "check_type": "contains",
                        "status": "PASS",
                        "reason_code": "substring_present",
                        "evidence": {"matched": True},
                    }
                ],
            }
        ],
    }


@pytest.mark.parametrize("status", ["FAIL", "ERROR"])
def test_false_pass_report_rejected(status):
    data = payload()
    data["cases"][0]["checks"][0]["status"] = status
    with pytest.raises(ValidationError):
        SuiteReport.model_validate(data)


@pytest.mark.parametrize("version", [True, 1.0, "1", 2])
def test_report_version_strict(version):
    data = payload()
    data["schema_version"] = version
    with pytest.raises(ValidationError):
        SuiteReport.model_validate(data)


def test_mutated_false_pass_cannot_replace_existing_report(tmp_path):
    report = SuiteReport.model_validate(payload())
    report.cases[0].checks[0].status = "FAIL"
    target = tmp_path / "result.json"
    target.write_text("previous", encoding="utf-8")
    with pytest.raises(ReportWriteError):
        write_json_report(report, target)
    assert target.read_text() == "previous"


def test_mixed_pass_fail_counts():
    from pathlib import Path

    suite = load_suite(Path(__file__).resolve().parents[2] / "examples/passing.yaml")
    suite.cases[0].checks[0].params = {"text": "missing phrase"}
    report = run_suite(suite)
    assert {check.status for check in report.cases[0].checks} == {"PASS", "FAIL"}
    assert report.cases[0].status == "FAIL"
    assert report.counts == {"pass": 0, "fail": 1, "error": 0, "total": 1}
