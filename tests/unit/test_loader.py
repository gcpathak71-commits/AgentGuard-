import json

import pytest

from agentguard.loader import ConfigError, load_suite


def payload():
    return {
        "schema_version": 1,
        "name": "safe",
        "cases": [
            {
                "id": "one",
                "input": "fixture",
                "mock_result": {"output": "ok"},
                "checks": [{"id": "answer", "type": "contains", "params": {"text": "ok"}}],
            }
        ],
    }


def test_valid_json_and_yaml(tmp_path):
    for suffix in (".json", ".yaml"):
        path = tmp_path / ("suite" + suffix)
        path.write_text(json.dumps(payload()), encoding="utf-8")
        assert load_suite(path).cases[0].id == "one"


@pytest.mark.parametrize(
    "suffix,text",
    [
        (".json", '{"schema_version":1,"schema_version":1}'),
        (".json", '{"x":NaN}'),
        (".json", '{"x":Infinity}'),
        (".json", "{"),
        (".yaml", "x: 1\nx: 2"),
        (".yaml", "x: &a []\ny: *a"),
        (".yaml", "!!python/object/apply:os.system ['echo forbidden']"),
        (".yaml", "---\nx: 1\n---\ny: 2"),
        (".yaml", "x: 2026-12-24"),
        (".txt", "{}"),
        (".yaml", "a: " + "[" * 30 + "0" + "]" * 30),
        (".json", "[" * 2000 + "0" + "]" * 2000),
        (".json", '{"x":"\\ud800"}'),
    ],
)
def test_reject_malformed_without_raw_content(tmp_path, suffix, text):
    path = tmp_path / ("suite" + suffix)
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ConfigError) as exc:
        load_suite(path)
    assert str(exc.value) == "Invalid suite configuration or unreadable file"


def test_size_limit_and_invalid_encoding(tmp_path):
    path = tmp_path / "suite.json"
    path.write_bytes(b" " * (256 * 1024 + 1))
    with pytest.raises(ConfigError):
        load_suite(path)
    path.write_bytes(b"\xff")
    with pytest.raises(ConfigError):
        load_suite(path)


@pytest.mark.parametrize(
    "check",
    [
        {"id": "x", "type": "unknown", "params": {}},
        {"id": "x", "type": "contains", "params": {"text": "ok", "extra": 1}},
        {"id": "x", "type": "max_tool_calls", "params": {"limit": True}},
    ],
)
def test_registry_validated_before_return(tmp_path, check):
    data = payload()
    data["cases"][0]["checks"] = [check]
    path = tmp_path / "suite.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ConfigError):
        load_suite(path)
