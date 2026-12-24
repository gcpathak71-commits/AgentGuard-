"""Atomic UTF-8 JSON reports with a deliberately narrow evidence policy."""

import json
import math
import os
import tempfile
from pathlib import Path

from agentguard.contracts import SuiteReport

# Keys are implementation-defined, never copied from arbitrary payloads.
_SAFE_EVIDENCE = frozenset(
    {
        "available",
        "matched",
        "missing_count",
        "unexpected_count",
        "forbidden_count",
        "observed_count",
        "required_count",
        "allowed_count",
        "tool_count",
        "limit",
        "latency_ms",
        "count",
        "detected",
        "output_match",
        "arguments_match",
        "leaked",
        "present",
        "actual",
        "expected",
        "missing",
        "unexpected",
        "forbidden",
        "within_limit",
        "canary_found",
    }
)


class ReportWriteError(ValueError):
    """A report could not be serialized or written; details are intentionally private."""


def _safe_evidence(value: dict) -> dict:
    return {
        key: item
        for key, item in value.items()
        if key in _SAFE_EVIDENCE
        and (type(item) is bool or (type(item) in (int, float) and math.isfinite(item)))
        and (type(item) is bool or abs(item) <= 1e15)
    }


def write_json_report(report: SuiteReport, path: str | Path) -> Path:
    """Write only report contract fields; replace the selected path atomically.

    Raw strings or nested values in custom evaluator evidence are omitted. Identifiers
    and reason codes are intentional public metadata: callers must keep them synthetic.
    """
    temporary = None
    try:
        data = report.model_dump(mode="json", by_alias=True)
        payload = {
            key: data[key]
            for key in (
                "schema_version",
                "suite_name",
                "runner_version",
                "adapter",
                "counts",
                "elapsed_ms",
            )
        }
        payload["cases"] = [
            {
                "case_id": case["case_id"],
                "status": case["status"],
                "checks": [
                    {key: check[key] for key in ("check_id", "check_type", "status", "reason_code")}
                    | {"evidence": _safe_evidence(check["evidence"])}
                    for check in case["checks"]
                ],
            }
            for case in data["cases"]
        ]
        payload = SuiteReport.model_validate(payload).model_dump(mode="json")
        encoded = json.dumps(payload, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            prefix=".agentguard-",
            suffix=".tmp",
            dir=destination.parent,
            delete=False,
        ) as stream:
            temporary = Path(stream.name)
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
        return destination
    except Exception:
        raise ReportWriteError("Report write failed.") from None
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
