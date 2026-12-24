"""Browser API acceptance checks against a real loopback HTTP server."""

import json
import threading
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from agentguard.web import ConsoleServer


@pytest.fixture
def console():
    with ConsoleServer(0) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        yield server
        server.shutdown()
        worker.join(timeout=5)


def request(server, path="/api/run", payload=None, token=True, headers=None):
    extra = {"Content-Type": "application/json"}
    if token:
        extra["X-AgentGuard-Token"] = server.token
    extra.update(headers or {})
    data = json.dumps(payload).encode() if payload is not None else None
    req = Request(server.origin + path, data=data, headers=extra)
    try:
        response = urlopen(req, timeout=10)
    except HTTPError as exc:
        response = exc
    with response:
        return response.status, response.read(), response.headers


@pytest.mark.parametrize(
    "example,status", [("passing", "PASS"), ("failing", "FAIL"), ("error", "ERROR")]
)
def test_examples_have_real_verdicts(console, example, status):
    code, body, _ = request(console, payload={"example": example})
    assert code == 200
    report = json.loads(body)["report"]
    assert report["cases"][0]["status"] == status
    assert report["counts"][status.lower()] == 1
    assert all(value not in body.decode() for value in ["SYNTHETIC_CANARY_123", "Forecast: sunny."])


def test_page_assets_and_session(console):
    for path in ["/", "/app.css", "/app.js", "/api/session"]:
        code, body, headers = request(console, path=path)
        assert code == 200 and body
        assert headers["Cache-Control"] == "no-store"
        assert "frame-ancestors 'none'" in headers["Content-Security-Policy"]
    assert request(console, path="/../../pyproject.toml")[0] == 404


@pytest.mark.parametrize(
    "headers,token",
    [({}, False), ({"Origin": "https://example.com"}, True), ({"Host": "example.com"}, True)],
)
def test_cross_site_and_unauthenticated_runs_rejected(console, headers, token):
    assert request(console, payload={"example": "passing"}, headers=headers, token=token)[0] == 403


@pytest.mark.parametrize(
    "payload",
    [
        {"example": "../../README"},
        {"example": "passing", "path": "README.md"},
        {"content": "!!python/object/apply:os.system ['echo PRIVATE']", "format": "yaml"},
        {"content": "x" * (262144 + 1), "format": "yaml"},
        {"content": "{}", "format": "json"},
        {"content": "{}", "format": "py"},
    ],
)
def test_invalid_uploads_return_safe_error(console, payload):
    code, body, _ = request(console, payload=payload)
    assert code == 400
    assert "report" not in json.loads(body)
    assert b"PRIVATE" not in body


def test_uploaded_json_uses_strict_engine(console):
    suite = {
        "schema_version": 1,
        "name": "upload-demo",
        "cases": [
            {
                "id": "one",
                "input": "PRIVATE_INPUT",
                "mock_result": {"output": "PRIVATE_OUTPUT"},
                "checks": [{"id": "one", "type": "contains", "params": {"text": "OUTPUT"}}],
            }
        ],
    }
    code, body, _ = request(console, payload={"content": json.dumps(suite), "format": "json"})
    assert code == 200
    assert json.loads(body)["report"]["cases"][0]["status"] == "PASS"
    assert b"PRIVATE_INPUT" not in body and b"PRIVATE_OUTPUT" not in body
