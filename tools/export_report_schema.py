"""Export the public report's structural schema without fixture/runtime data."""

import json
from pathlib import Path

from agentguard.contracts import SuiteReport

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "schemas" / "suite-report-v1.schema.json"


def schema_bytes() -> bytes:
    """Use stable JSON formatting and the existing model as the only schema source."""
    return (
        json.dumps(
            SuiteReport.model_json_schema(),
            ensure_ascii=False,
            allow_nan=False,
            indent=2,
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")


def main() -> None:
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_bytes(schema_bytes())


if __name__ == "__main__":
    main()
