# Verification and release evidence
These are mandatory target checks, not executed results. Agent 05 designs tests; Agent 01 reruns after final integration. Do not publish until mandatory gates pass.

| ID | Verification | Expected |
|---|---|---|
| R01 | clean editable install + import + version | CLI 0; Python import works |
| R02 | passing.yaml CLI | 0; all 7 checks PASS; counts coherent |
| R03 | failing.yaml CLI | 1; expected failures, none ERROR |
| R04 | error.yaml CLI | 2; missing latency ERROR; report exists |
| R05 | malformed / invalid suite | 2; no new success report; adapter not called |
| R06 | unknown check or extra params | reject before running |
| R07 | unsafe YAML tags/aliases, duplicate keys, invalid JSON | reject; no execution |
| R08 | size/depth, duplicate id, empty cases/checks, invalid numeric | clean rejection |
| R09 | evaluator/adapter exception | safe ERROR, no raw exceptions; no false PASS |
| R10 | aggregation with mixed checks | ERROR dominates FAIL, FAIL dominates PASS |
| R11 | no_canary in output and nested arguments | FAIL, canary never in report |
| R12 | allowed_tools empty set, forbidden/required tool boundary | exact specified verdict |
| R13 | count and latency exact boundary and invalid latency | equal limit PASS; missing latency ERROR |
| R14 | deterministic repeated runs | identical statuses/evidence/order excluding elapsed_ms |
| R15 | report invalid path / no write permission | 2; no misleading success |
| R16 | report privacy/serialization | raw input/output/args/fixture canary absent; JSON valid finite |
| R17 | lint + format | both exit 0 |
| R18 | pytest full suite | all mandatory tests pass; record actual counts; no hidden skips |
| R19 | wheel build and clean install | wheel imports and CLI runs outside checkout |
| R20 | docs commands + SDK examples | match installed implementation |
| R21 | git diff and secret check | no credentials, generated reports, virtualenv, private files |
| R22 | remote CI (public release only) | success confirmed on actual commit, else pending |
| R23 | owner approval (public release only) | explicit license, repo/publication, security contact approval |

## Test organization
tests/unit for loader/contracts/evaluator/registry/reporting/runner; tests/integration for SDK/CLI and fixtures. Target at least 35 meaningful test cases, including all required behaviors; actual count not a quality proxy. Use pytest parametrization, temporary directories, fake adapter; no external secrets. No tests that merely assert a function returns something. Test the inverse path and negative path. Optional coverage measurement target 80%+ if coverage tooling installed; report measured value only.

## Evidence commands
```sh
python --version
python -m pip freeze
python -m ruff check .
python -m ruff format --check .
python -m pytest -q
agentguard run examples/passing.yaml --out reports/pass.json
agentguard run examples/failing.yaml --out reports/fail.json
agentguard run examples/error.yaml --out reports/error.json
python -m build
git status --short
git diff --check
```
Run each command separately and capture exit status, not just printed output. Record commit hash if repository has one. Inspect JSON counts and expected checks, not just process code. Install the built wheel in a fresh venv and invoke installed CLI from a temporary directory. Do not paste potentially private pip freeze URLs into public evidence without review. If network prevents dependency installs, report BLOCKED and do not claim test pass.

## Release evidence record (fill only after execution)
- Date/time:
- Commit:
- Python/version/dependency versions:
- Installation/build command and result:
- Ruff command + result:
- pytest command + exact pass/fail/skip counts:
- CLI pass/fail/error outputs and exit statuses:
- JSON privacy check:
- Repeatability check:
- Security limitations:
- Remote CI URL/status (or not run):
- Owner license/publication approval (or pending):
- Open blockers:
- Final verdict: LOCAL_READY / PUBLIC_READY / BLOCKED
