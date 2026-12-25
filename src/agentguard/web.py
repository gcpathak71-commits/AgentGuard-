"""Loopback-only browser console for inert fixture evaluations."""

import json
import secrets
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from pathlib import Path

from agentguard.contracts import MAX_BYTES
from agentguard.loader import load_suite
from agentguard.reporting import write_json_report
from agentguard.runner import run_suite

EXAMPLES = {
    "passing": "Baseline contract",
    "failing": "Policy violation",
    "error": "Missing evidence",
}


class ConsoleServer(ThreadingHTTPServer):
    """Serve packaged assets and allowlisted evaluation operations on loopback."""

    daemon_threads = True

    def __init__(self, port: int = 8765):
        super().__init__(("127.0.0.1", port), ConsoleHandler)
        self.token = secrets.token_urlsafe(32)

    @property
    def origin(self) -> str:
        return f"http://127.0.0.1:{self.server_port}"


class ConsoleHandler(BaseHTTPRequestHandler):
    server: ConsoleServer

    def log_message(self, format: str, *args) -> None:
        """Do not log fixture data or request paths."""

    def _send(self, status: int, content: bytes, mime: str = "application/json") -> None:
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "connect-src 'self'; img-src 'self' data:; object-src 'none'; "
            "base-uri 'none'; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(content)

    def _json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload, allow_nan=False).encode("utf-8"))

    def _local(self) -> bool:
        return self.headers.get("Host") == self.server.origin.removeprefix("http://")

    def do_GET(self) -> None:
        if not self._local():
            self._json(403, {"error": "Local access only."})
            return
        assets = {
            "/": ("index.html", "text/html"),
            "/app.css": ("app.css", "text/css"),
            "/app.js": ("app.js", "text/javascript"),
        }
        pages = {
            "readme",
            "contributing",
            "security",
            "code_of_conduct",
            "community_backlog",
            "roadmap",
            "changelog",
            "community_readiness_report",
        }
        if self.path.startswith("/docs/") and self.path[6:] in pages:
            name = "doc-" + self.path[6:] + ".html"
            self._send(
                200, files("agentguard").joinpath("web_assets", name).read_bytes(), "text/html"
            )
            return
        if self.path == "/api/session":
            self._json(200, {"token": self.server.token, "examples": EXAMPLES})
        elif self.path in assets:
            name, mime = assets[self.path]
            self._send(200, files("agentguard").joinpath("web_assets", name).read_bytes(), mime)
        else:
            self._json(404, {"error": "Not found."})

    def do_POST(self) -> None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_BYTES * 6 + 1024:
                raise ValueError
            self.connection.settimeout(10)
            body = self.rfile.read(length)
        except Exception:
            self._json(400, {"error": "Invalid request size."})
            return
        if (
            not self._local()
            or self.headers.get("Origin") not in (None, self.server.origin)
            or not secrets.compare_digest(
                self.headers.get("X-AgentGuard-Token", "").encode("utf-8"),
                self.server.token.encode("utf-8"),
            )
        ):
            self._json(403, {"error": "Local session required. Reload the page."})
            return
        if self.path != "/api/run":
            self._json(404, {"error": "Not found."})
            return
        try:
            if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
                raise ValueError
            request = json.loads(body)
            if type(request) is not dict:
                raise ValueError
            if set(request) == {"example"} and request["example"] in EXAMPLES:
                content = (
                    files("agentguard")
                    .joinpath("web_fixtures", request["example"] + ".yaml")
                    .read_bytes()
                )
                suffix = ".yaml"
            elif set(request) == {"content", "format"}:
                if type(request["content"]) is not str or request["format"] not in ("json", "yaml"):
                    raise ValueError
                content = request["content"].encode("utf-8")
                suffix = "." + request["format"]
            else:
                raise ValueError
            if len(content) > MAX_BYTES:
                raise ValueError
            with tempfile.TemporaryDirectory(prefix="agentguard-web-") as folder:
                source, destination = (
                    Path(folder) / ("suite" + suffix),
                    Path(folder) / "report.json",
                )
                source.write_bytes(content)
                report = run_suite(load_suite(source, use_cache=False))
                write_json_report(report, destination)
                payload = json.loads(destination.read_text(encoding="utf-8"))
            self._json(200, {"report": payload})
        except Exception:
            self._json(400, {"error": "Invalid suite. Check the format, fields and 256 KiB limit."})


def serve(port: int = 8765) -> None:
    """Run a local development console, never a public web service."""
    with ConsoleServer(port) as server:
        print(f"AgentGuard console: {server.origin}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
