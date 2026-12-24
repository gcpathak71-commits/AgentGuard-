"""Trusted, in-process evaluator contract."""

from typing import Protocol

from agentguard.contracts import AgentResult, Check, CheckResult


class Evaluator(Protocol):
    """Inspect normalized metadata without executing fixture instructions."""

    def evaluate(self, check: Check, result: AgentResult) -> CheckResult: ...
