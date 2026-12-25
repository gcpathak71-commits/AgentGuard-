import json

import pytest

from agentguard import loader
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


def test_parsed_suite_cache_hit_returns_an_independent_copy(tmp_path, monkeypatch):
    loader._clear_suite_cache()
    path = tmp_path / "cache-hit.json"
    document = payload()
    document["name"] = "cache-hit"
    path.write_text(json.dumps(document), encoding="utf-8")
    parse_suite = loader._parse_suite
    calls = 0

    def counted_parse(data, suffix):
        nonlocal calls
        calls += 1
        return parse_suite(data, suffix)

    monkeypatch.setattr(loader, "_parse_suite", counted_parse)
    first = load_suite(path)
    first.name = "caller mutation"
    duplicate_path = tmp_path / "identical-content.json"
    duplicate_path.write_bytes(path.read_bytes())
    second = load_suite(duplicate_path)

    assert calls == 1
    assert second.name == "cache-hit"
    loader._clear_suite_cache()


def test_changed_suite_content_misses_cache_and_no_cache_bypasses(tmp_path, monkeypatch):
    loader._clear_suite_cache()
    path = tmp_path / "cache-miss.json"
    document = payload()
    document["name"] = "first"
    path.write_text(json.dumps(document), encoding="utf-8")
    parse_suite = loader._parse_suite
    calls = 0

    def counted_parse(data, suffix):
        nonlocal calls
        calls += 1
        return parse_suite(data, suffix)

    monkeypatch.setattr(loader, "_parse_suite", counted_parse)
    assert load_suite(path).name == "first"
    document["name"] = "second"
    path.write_text(json.dumps(document), encoding="utf-8")
    assert load_suite(path).name == "second"
    assert load_suite(path, use_cache=False).name == "second"
    assert calls == 3
    loader._clear_suite_cache()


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
