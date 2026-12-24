# Local release evidence

Execution timestamp (UTC): 2026-12-24T10:43:19.387958+00:00. Platform: Windows, Python 3.13.7. No commit exists; this was a planning-only directory initialized as a new local Git repository.

| Gate | Result | Evidence |
|---|---|---|
| R01 | PASS | New virtual environment; editable dev install, public import and installed version 0.1.0 succeed. |
| R02 | PASS | Passing example: exit 0, one PASS case, all seven checks PASS. |
| R03 | PASS | Failing example: exit 1, one FAIL case, response and forbidden-tool failures, no ERROR. |
| R04 | PASS | Error example: exit 2, one ERROR case, latency_missing report written. |
| R05 | PASS | Malformed/invalid suites return 2; no new report and no adapter invocation. |
| R06 | PASS | Unknown types, missing/extra parameters rejected before adapter execution. |
| R07 | PASS | Duplicate JSON/YAML keys, aliases, unsafe tags, multiple documents, malformed JSON rejected. |
| R08 | PASS | File size/depth, invalid types/numbers, duplicate IDs, empty cases/checks and bounds tested. |
| R09 | PASS | Adapter/evaluator failures and invalid returned contracts become safe ERROR; BaseException propagates. |
| R10 | PASS | Mixed PASS/FAIL and FAIL/ERROR aggregation; inconsistent constructed reports rejected. |
| R11 | PASS | Synthetic markers in output/nested arguments detected without exporting marker values. |
| R12 | PASS | Empty allowlist, required/forbidden lists and duplicate/name validation boundaries covered. |
| R13 | PASS | Equal tool-count/latency threshold PASS; absent latency ERROR; negative/nonfinite/bool numeric rejected. |
| R14 | PASS | Repeated SDK reports identical after removing elapsed_ms; case/check order preserved. |
| R15 | PASS | Invalid parent path returns 2; mocked permission/replace failure preserves prior file and safe errors. |
| R16 | PASS | Raw fixture input/output/arguments/canaries absent; UTF-8 finite JSON, evidence filtering and atomic write covered. |
| R17 | PASS | Ruff lint exit 0; format check exit 0 (63 files in final check). |
| R18 | PASS | 146 passed in 19.62s; zero failed, skipped or xfailed; reports/pytest.xml generated. |
| R19 | PASS | Isolated sdist+wheel build; fresh wheel environment; imports, console and SDK outside checkout verified. |
| R20 | PASS | Windows direct-venv equivalent of quickstart and SDK verified; POSIX execution pending remote CI. |
| R21 | PASS | git diff --check exit 0; new repository candidate audit covers untracked files, no generated candidates or credential-pattern findings. |
| R22 | PENDING | Public gate: no remote, commit, push or remote CI run; six-job matrix defined only. |
| R23 | PENDING | Public gate: owner license/contact/naming/publication approval pending. |

## Command records (temporary paths normalized)

Exact temporary paths are retained only in ignored local records. Full stdout/stderr and native statuses are stored locally in ignored `reports/final-verification.json`; initial install/build records are also in `reports/initial-verification.json`. Process statuses were captured directly with Python subprocess, avoiding PowerShell wrapper ambiguity.

- `"D:\Machine Learning\AgentGuard\.venv\Scripts\python.exe" -m ruff check .` — native exit 0 (expected 0).
- `"D:\Machine Learning\AgentGuard\.venv\Scripts\python.exe" -m ruff format --check .` — native exit 0 (expected 0).
- `"D:\Machine Learning\AgentGuard\.venv\Scripts\python.exe" -m pytest -o addopts= -q --junitxml=reports/pytest.xml` — native exit 0 (expected 0).
- `"D:\Machine Learning\AgentGuard\.venv\Scripts\python.exe" -m pip check` — native exit 0 (expected 0).
- `"D:\Machine Learning\AgentGuard\.venv\Scripts\agentguard.exe" version` — native exit 0 (expected 0).
- `"D:\Machine Learning\AgentGuard\.venv\Scripts\agentguard.exe" run examples/passing.yaml --out reports/passing.json` — native exit 0 (expected 0).
- `"D:\Machine Learning\AgentGuard\.venv\Scripts\agentguard.exe" run examples/failing.yaml --out reports/failing.json` — native exit 1 (expected 1).
- `"D:\Machine Learning\AgentGuard\.venv\Scripts\agentguard.exe" run examples/error.yaml --out reports/error.json` — native exit 2 (expected 2).
- `"D:\Machine Learning\AgentGuard\.venv\Scripts\python.exe" -m build` — native exit 0 (expected 0).
- `python -m venv "D:\Machine Learning\AgentGuard\.venv-wheel"` — native exit 0 (expected 0).
- `"D:\Machine Learning\AgentGuard\.venv-wheel\Scripts\python.exe" -m pip install "D:\Machine Learning\AgentGuard\dist\agentguard_local-0.1.0-py3-none-any.whl"` — native exit 0 (expected 0).
- `"D:\Machine Learning\AgentGuard\.venv-wheel\Scripts\python.exe" -m pip check` — native exit 0 (expected 0).
- `"D:\Machine Learning\AgentGuard\.venv-wheel\Scripts\python.exe" -c "import agentguard; assert agentguard.__version__ == "0.1.0"; print(agentguard.__file__)"` — native exit 0 (expected 0).
- `"D:\Machine Learning\AgentGuard\.venv-wheel\Scripts\agentguard.exe" version` — native exit 0 (expected 0).
- `"D:\Machine Learning\AgentGuard\.venv-wheel\Scripts\agentguard.exe" run "D:\Machine Learning\AgentGuard\examples\passing.yaml" --out <temporary-directory>\passing.json` — native exit 0 (expected 0).
- `"D:\Machine Learning\AgentGuard\.venv-wheel\Scripts\agentguard.exe" run "D:\Machine Learning\AgentGuard\examples\failing.yaml" --out <temporary-directory>\failing.json` — native exit 1 (expected 1).
- `"D:\Machine Learning\AgentGuard\.venv-wheel\Scripts\agentguard.exe" run "D:\Machine Learning\AgentGuard\examples\error.yaml" --out <temporary-directory>\error.json` — native exit 2 (expected 2).
- `"D:\Machine Learning\AgentGuard\.venv-wheel\Scripts\python.exe" -c "from agentguard import load_suite, run_suite; s=load_suite('D:\\Machine Learning\\AgentGuard\\examples\\passing.yaml'); r=run_suite(s); assert r.counts == {"pass":1,"fail":0,"error":0,"total":1}; print(r.counts)"` — native exit 0 (expected 0).
- `git diff --check` — native exit 0 (expected 0).
- `git ls-files --others --exclude-standard` — native exit 0 (expected 0).

## Dependencies and review limits

Resolved runtime: pydantic 2.14.4, pydantic-core 2.50.5, PyYAML 6.0.5, annotated-types 0.8.0, typing-extensions 4.16.0, typing-inspection 0.4.5. Dev: pytest 9.2.0, Ruff 0.17.8, build 1.6.1, setuptools 80.10.2. `pip check` succeeds in both environments. Dependency ranges are bounded; no lockfile is claimed.

A direct HTTPS query to `https://pypi.org/pypi/agentguard-local/json` returned HTTP 404 during this session. This is a provisional collision check, not reservation or publication authorization; owner must recheck before release.

No coverage percentage or benchmark is claimed. Credential review used private-key/GitHub-token/API-key patterns plus review of candidate paths; it is not a complete secrets audit. The new repository has no tracked diff, so untracked candidates were audited separately (74 at that checkpoint); environments, build artifacts and reports are ignored. Planning files were preserved. CI pin verification sources appear in handoffs/05_QA_COMMUNITY.md.

Local verdict: **LOCAL_READY**. No implementation blocker remains. Public release is pending R22/R23 and maintainer review.

## Browser console verification

Follow-up user-authorized scope: a loopback-only one-page browser console. Added14 HTTP integration
tests, bringing final regression to160 passed in26.72s, no failures/skips. Scoped source/test lint
and format exit0; packaged assets and fixtures verified; isolated build and fresh installed-wheel
browser API smoke checks exit0 outside checkout. Real browser controls produced PASS, FAIL and
ERROR. Console launch: `agentguard serve`, then http://127.0.0.1:8765. This runs fixture evaluations,
not the project's pytest command. Logs: reports/web-verification.json and reports/web-pytest.xml.
