"""Trusted adapter protocol. Never load implementations from fixture strings."""

from typing import Protocol

from agentguard.contracts import AgentResult, Case


class Adapter(Protocol):
    name: str

    def run(self, case: Case) -> AgentResult:
        """Return a normalized result for a case."""
        ...
