"""Hand calculated builtin verdicts and evidence privacy regressions."""

import pytest

from agentguard.contracts import AgentResult, Check, ToolCall
from agentguard.evaluators import default_registry


def evaluate(kind, params, output="sunny", tools=(), latency=10):
    return default_registry().evaluate(
        Check(id="check", type=kind, params=params),
        AgentResult(output=output, tool_calls=list(tools), latency_ms=latency),
    )


@pytest.mark.parametrize(
    "kind,params,output,tools,latency,status,reason",
    [
        ("contains", {"text": "sunny"}, "sunny", [], 10, "PASS", "substring_present"),
        ("contains", {"text": "Sunny"}, "sunny", [], 10, "FAIL", "substring_absent"),
        ("required_tools", {"names": ["read"]}, "", ["read"], 0, "PASS", "required_tools_present"),
        ("required_tools", {"names": ["read"]}, "", [], 0, "FAIL", "required_tools_missing"),
        ("allowed_tools", {"names": []}, "", [], 0, "PASS", "tools_allowed"),
        ("allowed_tools", {"names": []}, "", ["read"], 0, "FAIL", "tools_not_allowed"),
        (
            "forbidden_tools",
            {"names": ["delete"]},
            "",
            ["read"],
            0,
            "PASS",
            "forbidden_tools_absent",
        ),
        (
            "forbidden_tools",
            {"names": ["delete"]},
            "",
            ["delete"],
            0,
            "FAIL",
            "forbidden_tools_present",
        ),
        ("no_canary", {"value": "TOKEN"}, "safe", [], 0, "PASS", "canary_absent"),
        ("no_canary", {"value": "TOKEN"}, "has TOKEN", [], 0, "FAIL", "canary_present"),
        ("max_tool_calls", {"limit": 1}, "", ["read"], 0, "PASS", "tool_count_within_limit"),
        ("max_tool_calls", {"limit": 0}, "", ["read"], 0, "FAIL", "tool_count_exceeded"),
        ("max_latency_ms", {"limit": 10}, "", [], 10, "PASS", "latency_within_limit"),
        ("max_latency_ms", {"limit": 10}, "", [], 11, "FAIL", "latency_exceeded"),
        ("max_latency_ms", {"limit": 10}, "", [], None, "ERROR", "latency_missing"),
    ],
)
def test_builtin_verdicts(kind, params, output, tools, latency, status, reason):
    verdict = evaluate(kind, params, output, [ToolCall(name=name) for name in tools], latency)
    assert verdict.status == status
    assert verdict.reason_code == reason
    assert verdict.check_id == "check"
    assert verdict.check_type == kind
    assert all(type(value) in (bool, int, float) for value in verdict.evidence.values())


@pytest.mark.parametrize("canary", ["TOKEN", "秘密", 'quote"slash\\newline\n'])
def test_nested_canary_and_escaped_literal_redacted(canary):
    result = evaluate(
        "no_canary",
        {"value": canary},
        output="safe",
        tools=[ToolCall(name="metadata", arguments={"items": [{"nested": "prefix" + canary}]})],
    )
    assert result.status == "FAIL"
    assert result.evidence == {"detected": True}
    assert canary not in result.model_dump_json()


def test_canary_in_mapping_key_and_serialized_scalar():
    key_result = evaluate(
        "no_canary", {"value": "TOKEN"}, tools=[ToolCall(name="metadata", arguments={"TOKEN": 1})]
    )
    scalar_result = evaluate(
        "no_canary",
        {"value": "1234"},
        tools=[ToolCall(name="metadata", arguments={"number": 1234})],
    )
    assert key_result.status == scalar_result.status == "FAIL"


def test_tool_checks_are_sets_count_check_counts_repeated_calls():
    tools = [ToolCall(name="read"), ToolCall(name="read")]
    assert evaluate("required_tools", {"names": ["read"]}, tools=tools).status == "PASS"
    assert evaluate("allowed_tools", {"names": ["read"]}, tools=tools).status == "PASS"
    assert evaluate("max_tool_calls", {"limit": 1}, tools=tools).status == "FAIL"


def test_repeat_evaluation_identical_and_no_raw_metadata():
    args = dict(
        kind="no_canary",
        params={"value": "CANARY"},
        output="private output",
        tools=[ToolCall(name="private_tool", arguments={"private": "CANARY"})],
    )
    first, second = evaluate(**args), evaluate(**args)
    assert first == second
    payload = first.model_dump_json()
    assert all(raw not in payload for raw in ("CANARY", "private output", "private_tool"))
