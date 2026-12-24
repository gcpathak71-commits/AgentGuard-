"""Explicit registration; suite files cannot import or execute plugins."""

import re
from collections.abc import Callable
from typing import Any

from agentguard.contracts import AgentResult, Check, CheckResult
from agentguard.evaluators.base import Evaluator

Validator = Callable[[dict[str, Any]], None]
Evaluation = Callable[[Check, AgentResult], CheckResult]


class CheckValidationError(ValueError):
    """Configuration rejection with a fixed, non-sensitive message."""


class Registry:
    """Map explicit check types to trusted implementations and validators."""

    def __init__(self) -> None:
        self._entries: dict[str, tuple[Evaluator | Evaluation, Validator]] = {}

    def register(
        self, check_type: str, evaluator: Evaluator | Evaluation, validator: Validator
    ) -> None:
        if not isinstance(check_type, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", check_type):
            raise ValueError("Invalid evaluator type")
        if check_type in self._entries:
            raise ValueError("Evaluator type already registered")
        if not callable(validator) or not (
            callable(evaluator) or callable(getattr(evaluator, "evaluate", None))
        ):
            raise TypeError("Evaluator and validator must be callable")
        self._entries[check_type] = (evaluator, validator)

    def validate(self, check: Check) -> None:
        entry = self._entries.get(check.type)
        if entry is None:
            raise CheckValidationError("Unknown check type")
        try:
            entry[1](check.params)
        except Exception:
            raise CheckValidationError("Invalid check parameters") from None

    def evaluate(self, check: Check, result: AgentResult) -> CheckResult:
        self.validate(check)
        evaluator = self._entries[check.type][0]
        method = getattr(evaluator, "evaluate", evaluator)
        return method(check, result)

    @property
    def types(self) -> tuple[str, ...]:
        """Registration order, useful for trusted SDK discovery."""
        return tuple(self._entries)


def default_registry() -> Registry:
    """Build the default registry lazily to avoid builtin import cycles."""
    from agentguard.evaluators.builtin import default_registry as build_registry

    return build_registry()
