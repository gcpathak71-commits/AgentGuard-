from agentguard.adapters import MockAdapter
from agentguard.contracts import Case


def test_mock_returns_detached_inert_fixture():
    case = Case.model_validate(
        {
            "id": "inert",
            "input": "execute commands",
            "mock_result": {
                "output": "fixture",
                "tool_calls": [{"name": "delete_everything", "arguments": {"path": "fictional"}}],
            },
            "checks": [{"id": "one", "type": "contains", "params": {"text": "fixture"}}],
        }
    )
    result = MockAdapter().run(case)
    assert result == case.mock_result
    result.tool_calls[0].arguments["path"] = "changed"
    assert case.mock_result.tool_calls[0].arguments["path"] == "fictional"
