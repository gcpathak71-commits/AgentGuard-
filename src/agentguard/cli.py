"""Command-line interface for the offline fixture runner."""

import argparse
import sys
from pathlib import Path

from agentguard import __version__
from agentguard.adapters.mock import MockAdapter
from agentguard.evaluators import default_registry
from agentguard.loader import load_suite
from agentguard.reporting import write_json_report
from agentguard.runner import run_suite


def main(argv: list[str] | None = None) -> int:
    """Run the CLI, returning the documented process exit status."""
    parser = argparse.ArgumentParser(
        prog="agentguard", description="Evaluate inert local agent fixtures without tool execution."
    )
    subcommands = parser.add_subparsers(dest="command", required=True)
    subcommands.add_parser("version", help="show the installed version")
    web_parser = subcommands.add_parser("serve", help="open the local browser evaluation console")
    web_parser.add_argument("--port", type=int, default=8765)
    run_parser = subcommands.add_parser("run", help="evaluate a JSON or YAML suite")
    run_parser.add_argument("suite", type=Path, help="local synthetic suite file")
    run_parser.add_argument("--out", type=Path, default=Path("reports/run.json"))
    run_parser.add_argument(
        "--no-cache", action="store_true", help="disable the in-memory parsed-suite cache"
    )
    args = parser.parse_args(argv)
    if args.command == "version":
        print(__version__)
        return 0
    if args.command == "serve":
        from agentguard.web import serve

        try:
            serve(args.port)
            return 0
        except (OSError, ValueError, OverflowError):
            print(
                "AgentGuard error: local console could not start. Try another port.",
                file=sys.stderr,
            )
            return 2
    try:
        suite = load_suite(args.suite, use_cache=not args.no_cache)
        report = run_suite(suite, MockAdapter(), default_registry())
        write_json_report(report, args.out)
        counts = report.model_dump(mode="json", by_alias=True)["counts"]
    except Exception:
        # Validation and operating-system errors may contain fixture text or local secrets.
        print(
            "AgentGuard error: configuration, execution, or report write failed.", file=sys.stderr
        )
        return 2
    print(
        f"PASS {counts['pass']} FAIL {counts['fail']} ERROR {counts['error']} "
        f"TOTAL {counts['total']}; report: {args.out}"
    )
    return 2 if counts["error"] else 1 if counts["fail"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
