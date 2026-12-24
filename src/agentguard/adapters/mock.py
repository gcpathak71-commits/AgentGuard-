"""An entirely offline adapter returning inert, validated fixture results."""

from agentguard.contracts import AgentResult, Case


class MockAdapter:
    name = "mock"

    def run(self, case: Case) -> AgentResult:
        return AgentResult.model_validate(case.mock_result.model_dump())
