"""Full-string equality boundaries, preexecution rejection and report privacy."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from agentguard import AgentResult, Check, Suite, run_suite
from agentguard.evaluators import CheckValidationError, builtin, default_registry
from agentguard.loader import ConfigError
from agentguard.reporting import write_json_report


@pytest.mark.parametrize(
    "expected,actual,matched",
    [
        ("answer", "answer", True),
        ("answer", "an answer", False),
        ("", "", True),
        ("", " ", False),
        (" ", " ", True),
        ("answer", "Answer", False),
        ("answer", "answer ", False),
        ("answer\n", "answer", False),
        ("answer\r\n", "answer\n", False),
        ("é", "é", True),
        ("é", "e\u0301", False),
        ("你好", "你好", True),
        ("☀", "sun", False),
        ("x" * 16000, "x" * 16000, True),
    ],
)
def test_literal_equality(expected, actual, matched):
    check = Check(id="equality", type="exact_match", params={"text": expected})
    result = default_registry().evaluate(check, AgentResult(output=actual))
    assert result.status == ("PASS" if matched else "FAIL")
    assert result.reason_code == ("response_equal" if matched else "response_not_equal")
    assert result.evidence == {"matched": matched}


@pytest.mark.parametrize(
    "params",
    [
        {},
        {"text": "ok", "extra": 1},
        {"text": None},
        {"text": True},
        {"text": 1},
        {"text": []},
        {"text": "x" * 16001},
    ],
)
def test_invalid_parameters(params):
    with pytest.raises(CheckValidationError):
        default_registry().validate(
            Check.model_construct(id="equality", type="exact_match", params=params)
        )


def suite(expected="SYNTHETIC_EXPECTED", actual="SYNTHETIC_OBSERVED"):
    return Suite.model_validate(
        {
            "schema_version": 1,
            "name": "exact-tests",
            "cases": [
                {
                    "id": "one",
                    "input": "SYNTHETIC_INPUT",
                    "mock_result": {"output": actual},
                    "checks": [
                        {"id": "equality", "type": "exact_match", "params": {"text": expected}}
                    ],
                }
            ],
        }
    )


def test_invalid_parameters_prevent_adapter_execution():
    document = suite()
    document.cases[0].checks[0].params = {}

    class Spy:
        name = "mock"
        calls = 0

        def run(self, case):
            self.calls += 1
            return AgentResult(output="")

    adapter = Spy()
    with pytest.raises(ConfigError):
        run_suite(document, adapter)
    assert adapter.calls == 0


def test_evaluator_exception_is_safe_error(monkeypatch):
    def broken(check, result):
        raise RuntimeError("SYNTHETIC_EXCEPTION")

    monkeypatch.setattr(builtin, "exact_match", broken)
    report = run_suite(suite(), registry=default_registry())
    check = report.cases[0].checks[0]
    assert check.status == "ERROR" and check.reason_code == "evaluator_error"
    assert report.counts == {"pass": 0, "fail": 0, "error": 1, "total": 1}
    assert "SYNTHETIC_EXCEPTION" not in report.model_dump_json()


@pytest.mark.parametrize("matched", [True, False])
def test_report_never_contains_expected_or_observed_text(tmp_path, matched):
    actual = "SYNTHETIC_EXPECTED" if matched else "SYNTHETIC_OBSERVED"
    report = run_suite(suite(actual=actual))
    destination = tmp_path / "report.json"
    write_json_report(report, destination)
    text = destination.read_text(encoding="utf-8")
    assert not any(
        value in text for value in ["SYNTHETIC_EXPECTED", "SYNTHETIC_OBSERVED", "SYNTHETIC_INPUT"]
    )
    assert json.loads(text)["cases"][0]["checks"][0]["evidence"] == {"matched": matched}


@pytest.mark.parametrize("expected,actual,code", [("ok", "ok", 0), ("ok", "not ok", 1)])
def test_installed_cli_exact_response(tmp_path, expected, actual, code):
    source, target = tmp_path / "suite.json", tmp_path / "report.json"
    source.write_text(suite(expected, actual).model_dump_json(), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "agentguard.cli", "run", str(source), "--out", str(target)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert result.returncode == code
    assert json.loads(target.read_text())["counts"]["pass" if code == 0 else "fail"] == 1


def test_invalid_cli_parameters_exit_two_without_report(tmp_path):
    document = suite().model_dump()
    document["cases"][0]["checks"][0]["params"] = {}
    source, target = tmp_path / "invalid.json", tmp_path / "report.json"
    source.write_text(json.dumps(document), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "agentguard.cli", "run", str(source), "--out", str(target)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert result.returncode == 2 and not target.exists()


def test_new_example_runs_with_all_passes():
    from agentguard import load_suite

    path = Path(__file__).resolve().parents[2] / "examples/exact-match.yaml"
    assert run_suite(load_suite(path)).counts == {"pass": 2, "fail": 0, "error": 0, "total": 2}


def test_missing_adapter_output_is_error_not_empty_match():
    class MissingOutput:
        name = "mock"

        def run(self, case):
            return AgentResult.model_construct()

    report = run_suite(suite(expected="", actual=""), adapter=MissingOutput())
    assert report.cases[0].checks[0].status == "ERROR"
    assert report.cases[0].checks[0].reason_code == "adapter_error"
