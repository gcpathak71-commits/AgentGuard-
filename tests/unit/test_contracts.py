import copy
import math

import pytest
from pydantic import ValidationError

from agentguard.contracts import AgentResult, Check, Suite, ToolCall


def suite_data():
    return {
        "schema_version": 1,
        "name": "synthetic-suite",
        "cases": [
            {
                "id": "one",
                "input": "fixture",
                "mock_result": {"output": "yes"},
                "checks": [{"id": "answer", "type": "contains", "params": {"text": "yes"}}],
            }
        ],
    }


def test_valid_schema():
    suite = Suite.model_validate(suite_data())
    assert suite.cases[0].mock_result.tool_calls == []
    assert suite.cases[0].mock_result.latency_ms is None


@pytest.mark.parametrize("version", [True, "1", 1.0, 2, None])
def test_schema_version_is_exact(version):
    data = suite_data()
    data["schema_version"] = version
    with pytest.raises(ValidationError):
        Suite.model_validate(data)


@pytest.mark.parametrize("field,value", [("cases", []), ("unexpected", 1), ("name", "")])
def test_invalid_suite_fields(field, value):
    data = suite_data()
    data[field] = value
    with pytest.raises(ValidationError):
        Suite.model_validate(data)


def test_duplicate_case_and_check_ids():
    data = suite_data()
    data["cases"].append(copy.deepcopy(data["cases"][0]))
    with pytest.raises(ValidationError):
        Suite.model_validate(data)
    data = suite_data()
    data["cases"][0]["checks"] *= 2
    with pytest.raises(ValidationError):
        Suite.model_validate(data)


@pytest.mark.parametrize("latency", [True, "12", -1, math.nan, math.inf])
def test_invalid_latency(latency):
    with pytest.raises(ValidationError):
        AgentResult(output="", latency_ms=latency)


@pytest.mark.parametrize("value", [{"x": {1, 2}}, {1: "x"}, {"x": math.nan}, {"x": b"a"}])
def test_arguments_and_params_require_json(value):
    with pytest.raises(ValidationError):
        ToolCall(name="fixture", arguments=value)
    with pytest.raises(ValidationError):
        Check(id="check", type="contains", params=value)


def test_bounded_collections_and_text():
    with pytest.raises(ValidationError):
        AgentResult(output="x" * 16001)
    with pytest.raises(ValidationError):
        AgentResult(output="", tool_calls=[{"name": "fixture"}] * 101)
    nested = {}
    for _ in range(20):
        nested = {"nested": nested}
    with pytest.raises(ValidationError):
        ToolCall(name="fixture", arguments=nested)


def test_sdk_rejects_invalid_unicode():
    data = suite_data()
    data["cases"][0]["input"] = "\ud800"
    with pytest.raises(ValidationError):
        Suite.model_validate(data)


def test_sdk_enforces_full_document_depth():
    data = suite_data()
    nested = {"leaf": "value"}
    for _ in range(12):
        nested = {"nested": nested}
    data["cases"][0]["mock_result"]["tool_calls"] = [{"name": "fixture", "arguments": nested}]
    with pytest.raises(ValidationError):
        Suite.model_validate(data)
