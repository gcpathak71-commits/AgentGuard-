"""Synchronous evaluation orchestration with explicit fail-closed results."""

from time import perf_counter

from agentguard.adapters import Adapter, MockAdapter
from agentguard.contracts import AgentResult, CaseResult, Check, CheckResult, Suite, SuiteReport
from agentguard.evaluators.registry import Registry, default_registry
from agentguard.loader import ConfigError


def _error(check: Check, reason: str) -> CheckResult:
    return CheckResult(
        check_id=check.id, check_type=check.type, status="ERROR", reason_code=reason, evidence={}
    )


def run_suite(
    suite: Suite, adapter: Adapter | None = None, registry: Registry | None = None
) -> SuiteReport:
    """Validate the complete suite before invoking the trusted adapter once per case."""
    registry = registry if registry is not None else default_registry()
    adapter = adapter if adapter is not None else MockAdapter()
    try:
        suite = Suite.model_validate(suite.model_dump())
        for case in suite.cases:
            for check in case.checks:
                registry.validate(check)
    except Exception:
        raise ConfigError("Invalid suite configuration") from None
    started = perf_counter()
    cases = []
    for case in suite.cases:
        try:
            normalized = adapter.run(case.model_copy(deep=True))
            if not isinstance(normalized, AgentResult):
                raise ValueError("Invalid adapter result")
            result = AgentResult.model_validate(normalized.model_dump())
        except Exception:
            checks = [_error(check, "adapter_error") for check in case.checks]
        else:
            checks = []
            for check in case.checks:
                try:
                    checked = registry.evaluate(
                        check.model_copy(deep=True), result.model_copy(deep=True)
                    )
                    checked = CheckResult.model_validate(checked.model_dump())
                    if checked.check_id != check.id or checked.check_type != check.type:
                        raise ValueError("Evaluator returned incorrect identity")
                except Exception:
                    checked = _error(check, "evaluator_error")
                checks.append(checked)
        status = "PASS"
        if any(check.status == "ERROR" for check in checks):
            status = "ERROR"
        elif any(check.status == "FAIL" for check in checks):
            status = "FAIL"
        cases.append(CaseResult(case_id=case.id, status=status, checks=checks))
    counts = {"pass": 0, "fail": 0, "error": 0, "total": len(cases)}
    for case in cases:
        counts[case.status.lower()] += 1
    return SuiteReport(
        suite_name=suite.name,
        runner_version="0.1.0",
        adapter="mock",
        counts=counts,
        elapsed_ms=(perf_counter() - started) * 1000,
        cases=cases,
    )
