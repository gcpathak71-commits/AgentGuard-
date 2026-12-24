"""Run the notebook's three offline SDK scenarios without notebook dependencies."""

import argparse
from pathlib import Path

from agentguard import SuiteReport, load_suite, run_suite
from agentguard.reporting import write_json_report

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = {"passing": "PASS", "failing": "FAIL", "error": "ERROR"}


def run_walkthrough(out_dir: Path) -> dict[str, SuiteReport]:
    """Run inert shipped fixtures, assert expected verdicts and save redacted reports."""
    reports = {}
    for example, status in EXPECTED.items():
        report = run_suite(load_suite(ROOT / "examples" / (example + ".yaml")))
        expected = {
            "pass": int(status == "PASS"),
            "fail": int(status == "FAIL"),
            "error": int(status == "ERROR"),
            "total": 1,
        }
        if report.counts != expected or report.cases[0].status != status:
            raise RuntimeError("Unexpected walkthrough result")
        write_json_report(report, out_dir / (example + ".json"))
        reports[example] = report
    if reports["error"].cases[0].checks[0].reason_code != "latency_missing":
        raise RuntimeError("Unexpected missing-evidence result")
    return reports


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path("reports/notebook"))
    args = parser.parse_args()
    for name, report in run_walkthrough(args.out_dir).items():
        print(f"{name}: {report.cases[0].status}; {report.counts}")


if __name__ == "__main__":
    main()
