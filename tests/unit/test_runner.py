import pytest

from agentguard.contracts import AgentResult, CheckResult, Suite
from agentguard.evaluators.registry import default_registry
from agentguard.loader import ConfigError
from agentguard.runner import run_suite


def suite():
    return Suite.model_validate(
        {
            "schema_version": 1,
            "name": "safe",
            "cases": [
                {
                    "id": "one",
                    "input": "private prompt",
                    "mock_result": {"output": "ok"},
                    "checks": [
                        {"id": "a", "type": "contains", "params": {"text": "ok"}},
                        {"id": "b", "type": "max_latency_ms", "params": {"limit": 1}},
                    ],
                }
            ],
        }
    )


class SpyAdapter:
    name = "mock"

    def __init__(self, broken=False):
        self.calls = 0
        self.broken = broken

    def run(self, case):
        self.calls += 1
        if self.broken:
            raise RuntimeError("sensitive exception")
        return AgentResult(output="wrong")


def test_aggregation_and_single_call():
    adapter = SpyAdapter()
    report = run_suite(suite(), adapter)
    assert adapter.calls == 1
    assert report.counts == {"pass": 0, "fail": 0, "error": 1, "total": 1}
    assert [check.status for check in report.cases[0].checks] == ["FAIL", "ERROR"]


def test_adapter_exception_is_safe_error():
    report = run_suite(suite(), SpyAdapter(broken=True))
    assert report.cases[0].status == "ERROR"
    assert {check.reason_code for check in report.cases[0].checks} == {"adapter_error"}
    assert "sensitive" not in report.model_dump_json()


def test_invalid_check_never_calls_adapter():
    invalid = suite()
    invalid.cases[0].checks[0].type = "unknown"
    adapter = SpyAdapter()
    with pytest.raises(ConfigError):
        run_suite(invalid, adapter)
    assert adapter.calls == 0


def test_evaluator_exception_is_safe_error():
    registry = default_registry()

    def broken(check, result):
        raise RuntimeError("private exception")

    registry.register("broken", broken, lambda params: None)
    custom = suite()
    custom.cases[0].checks[0].type = "broken"
    report = run_suite(custom, registry=registry)
    assert report.cases[0].checks[0].reason_code == "evaluator_error"
    assert "private" not in report.model_dump_json()


def test_repeatability_and_order():
    first = run_suite(suite()).model_dump()
    second = run_suite(suite()).model_dump()
    first.pop("elapsed_ms")
    second.pop("elapsed_ms")
    assert first == second
    assert [check["check_id"] for check in first["cases"][0]["checks"]] == ["a", "b"]


def test_failure_dominates_pass():
    data = suite()
    data.cases[0].mock_result.latency_ms = 1
    report = run_suite(data, SpyAdapter())
    assert report.cases[0].status == "ERROR"
    data.cases[0].checks.pop()
    report = run_suite(data, SpyAdapter())
    assert report.cases[0].status == "FAIL"
    assert report.counts["fail"] == 1


def test_invalid_adapter_result_is_error():
    class InvalidAdapter:
        name = "mock"

        def run(self, case):
            return {"output": "ok"}

    report = run_suite(suite(), InvalidAdapter())
    assert all(check.reason_code == "adapter_error" for check in report.cases[0].checks)


def test_wrong_evaluator_identity_is_error():
    registry = default_registry()
    registry.register(
        "wrong_identity",
        lambda check, result: CheckResult(
            check_id="wrong", check_type="wrong_identity", status="PASS", reason_code="ok"
        ),
        lambda params: None,
    )
    data = suite()
    data.cases[0].checks[0].type = "wrong_identity"
    report = run_suite(data, registry=registry)
    assert report.cases[0].checks[0].status == "ERROR"
    assert report.cases[0].checks[0].reason_code == "evaluator_error"


def test_base_exception_is_not_swallowed():
    class InterruptedAdapter:
        name = "mock"

        def run(self, case):
            raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        run_suite(suite(), InterruptedAdapter())
