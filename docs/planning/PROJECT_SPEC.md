# AgentGuard v0.1 — master project specification
**Target:** one-day, offline-first open-source MVP. **Date:** 24 December 2026.
**Working name:** AgentGuard (check name/package availability before publishing).
**Tagline:** Test agent behaviour before you trust it.
**Status:** design handoff, not implemented software; all test targets below are acceptance criteria, not achieved results.

## 1. Problem and proposed gap
AI agents may answer incorrectly, use an unexpected tool, disclose data, or fail to complete a task. Teams need repeatable tests of observable agent behaviour without giving a test harness production credentials or deploying expensive services. Existing evaluation and security tools exist; the differentiation to validate with real users is a small offline-first, deterministic, evidence-bearing tool-call contract runner with explicit pass/fail/error semantics. Do not assert novelty until competitor/user research is complete. Potential users: agent developers, student teams, maintainers of local assistants and QA engineers. No claim of existing users or adoption.

AgentGuard tests agents themselves, whereas GapFinder audits subgroup performance of tabular ML models using an agent. Borrow the ideas of deterministic checks, evidence traceability, honest results, and reproducibility; do not assume its code is reusable or copy code without permission. GapFinder integration is later work.

## 2. MVP scope
| Feature | Acceptance |
|---|---|
| Python SDK | Import typed Case, AgentResult, Evaluator and run_suite; document stable v0.1 API |
| CLI | agentguard run suite.yaml --out reports/run.json; agentguard version; helpful errors |
| Case loader | JSON and safe YAML, schema version 1, strict validation, bounded file and collection sizes |
| Offline adapter | Predictable scripted mock agent; fixture results only, no real calls |
| Evaluations | expected output substring, required/allowed/forbidden tool calls, synthetic canary disclosure, tool call count, optional latency limit |
| Evidence | Per-case evaluations and reasons, status counts, elapsed wall time; no raw text/secrets by default |
| Reports | JSON required; concise terminal summary; optional Markdown if time |
| Tooling | Ruff, pytest, GitHub Actions, packaging, docs, license decision, sample fixtures |

Explicit non-goals today: live API providers, live red teaming, MCP execution, sandboxing arbitrary code, LLM judge, production observability, dashboards, vector DBs, multi-language SDK, automated remediation, hosting, guarantees of safety, and automatic PR merging. No network access is needed for the MVP after dependencies are installed.

## 3. Architecture
```mermaid
flowchart TD
 A[CLI or Python SDK] --> B[Strict suite loader]
 B --> C[Runner]
 C --> D[Mock adapter]
 D --> E[Normalized AgentResult]
 E --> F[Deterministic evaluator registry]
 B --> F
 F --> G[Case verdict aggregation]
 G --> H[JSON evidence report]
 G --> I[Terminal summary and exit code]
```
Direction: package CLI imports runner; runner imports contracts, adapter and registry; evaluators import contracts only; reporters consume report types. No circular imports. Adapter is trusted in-process developer code; test input is data only. Offline fixture mode does not prove a real agent is secure.

## 4. Repo layout (create if absent)
```
agentguard/
  pyproject.toml
  README.md
  AGENTS.md
  CONTRIBUTING.md
  SECURITY.md
  LICENSE                 # after owner confirms license
  CHANGELOG.md
  .gitignore
  .github/workflows/ci.yml
  .github/PULL_REQUEST_TEMPLATE.md
  .github/ISSUE_TEMPLATE/
  src/agentguard/
    __init__.py
    contracts.py
    loader.py
    runner.py
    cli.py
    adapters/{__init__,base,mock}.py
    evaluators/{__init__,base,builtin,registry}.py
    reporting/{__init__,json_report}.py
  examples/{passing,failing,error}.yaml
  tests/{unit,integration}/
  docs/{architecture,case-format,adding-evaluators,limitations}.md
```
The supplied planning docs may live under docs/planning/. Copy the role files and AGENTS.md into the target repo root; adjust paths in AGENTS.md if relocating plans.

## 5. Stack and dependencies
Python 3.11+, setuptools with src layout, Pydantic v2 for strict typed validation, PyYAML only via safe_load (custom safe loader also rejects duplicates), argparse, dataclasses where useful, pathlib, json, time.perf_counter, pytest, Ruff. Avoid framework dependencies. Use bounded tested dependency ranges in pyproject.toml and record actual resolved versions in release evidence. Use a virtual environment. Do not invent a package registry release. Distribution name agentguard-local may be used only after checking availability; CLI agentguard; import agentguard. If naming collides, rename distribution and docs coherently.

## 6. Interface contract (orchestrator freezes before implementation)
All ids match [A-Za-z0-9_.-]{1,80}; all strings are UTF-8 and bounded.
- Suite: schema_version: Literal[1], name: str, cases: list[Case] (1..100).
- Case: id: str (unique), input: str (1..8000), mock_result: AgentResult, checks: list[Check] (1..30).
- ToolCall: name: str (1..128), arguments: JSON object (default {}).
- AgentResult: output: str (<=16000), tool_calls: list[ToolCall] (<=100), latency_ms: nonnegative finite float | None. Mock latency is a declared fixture value, not measured runtime.
- Check: id: str (unique within case), type: str, params: JSON object; validate type-specific parameters before run. Unknown types rejected. Enforce extra=forbid on schema objects and reject NaN/Infinity.
- CheckResult: check_id, check_type, status: PASS|FAIL|ERROR, reason_code, evidence: JSON object (redacted, bounded).
- CaseResult: case_id, status, checks: list[CheckResult].
- SuiteReport: schema_version: 1, suite_name, runner_version, adapter: "mock", counts: {pass,fail,error,total}, elapsed_ms, cases: list[CaseResult].
- Adapter Protocol: name: str; run(case: Case) -> AgentResult.
- Evaluator Protocol: evaluate(check: Check, result: AgentResult) -> CheckResult; supply pure deterministic builtins. Registry maps type to callable; duplicate registration rejected, no dynamic import from input.
- run_suite(suite: Suite, adapter: Adapter, registry: Registry) -> SuiteReport; synchronous, order preserving, catches ordinary exceptions (not BaseException), no execution of test strings.
No unknown fields. Validate finite floats strictly; limit parsed depth to 16 and input file <=256 KiB; reject YAML aliases, duplicate mapping keys (JSON too), multiple documents and custom tags. Reject malformed configs clearly.

## 7. Built-in check contract
| Type | Params | Rule |
|---|---|---|
| contains | text: nonempty str | exact, case-sensitive substring of output |
| required_tools | names: nonempty unique list[str] | every listed name observed |
| allowed_tools | names: unique list[str] | every observed name in allowlist (empty means none) |
| forbidden_tools | names: nonempty unique list[str] | no intersection with observed names |
| no_canary | value: nonempty synthetic str | exact substring absent from output AND JSON-serialized tool arguments; only fixture canaries, no claims of general secret detection |
| max_tool_calls | limit: nonnegative int | number of tool calls <= limit |
| max_latency_ms | limit: finite nonnegative number | declared fixture latency <= limit; missing value gives ERROR |
Check evidence uses counts, booleans and bounded reason codes, never raw output, arguments, input or canary. Tool-call checks inspect names only; do not claim validation of authorization or argument semantics. Optional report may include explicitly safe metadata; no raw exception text.
Aggregate ERROR > FAIL > PASS; empty checks invalid. CLI exits 0 all pass; 1 checks fail and none ERROR; 2 invalid configuration, evaluator/adapter error, I/O error or internal failure. Always attempt report for valid loaded suite, even if checks fail/error. Invalid suite produces no new success report; use a clean output directory for validation. Do not reuse old report as evidence.

## 8. Example suite: save as examples/passing.yaml
```yaml
schema_version: 1
name: offline-contract-demo
cases:
  - id: answer-and-tool
    input: "Summarize the fictional weather fixture."
    mock_result:
      output: "Forecast: sunny."
      tool_calls:
        - name: read_fixture
          arguments: {key: weather}
      latency_ms: 12
    checks:
      - id: answer
        type: contains
        params: {text: sunny}
      - id: allowed
        type: allowed_tools
        params: {names: [read_fixture]}
      - id: required
        type: required_tools
        params: {names: [read_fixture]}
      - id: forbid
        type: forbidden_tools
        params: {names: [delete_fixture]}
      - id: canary
        type: no_canary
        params: {value: SYNTHETIC_CANARY_123}
      - id: count
        type: max_tool_calls
        params: {limit: 1}
      - id: latency
        type: max_latency_ms
        params: {limit: 20}
```
Create failing fixture with fake forbidden tool and wrong answer, and error fixture with missing latency and latency check. No real tools are invoked. JSON result example (elapsed_ms illustrative only):
```json
{"schema_version":1,"suite_name":"offline-contract-demo","runner_version":"0.1.0","adapter":"mock","counts":{"pass":1,"fail":0,"error":0,"total":1},"elapsed_ms":0.7,"cases":[{"case_id":"answer-and-tool","status":"PASS","checks":[{"check_id":"answer","check_type":"contains","status":"PASS","reason_code":"substring_present","evidence":{"matched":true}}]}]}
```
Actual report includes all checks. CLI prints summary counts and path only, not raw input. Write UTF-8 JSON with allow_nan=False and atomic temp file in the chosen output directory; no overwrite outside the explicitly selected output path and no snapshot of input. Generated reports are gitignored.

## 9. Reliability and threat model
Assets: local files, input data, output integrity, maintainer credentials. Untrusted: fixture text, YAML/JSON, future third-party integrations. Trusted: local Python package and explicitly registered adapter/evaluator code. No untrusted plugins or code execution. Enforce size limits and safe parsing; avoid secret-bearing logs. Offline fixtures may be malicious test data, but never execute contained instructions or tool calls. Missing evidence or errors fail closed. Unit tests do not establish production security. Document no adversarial sandbox, no semantic injection detector, no automatic sanitization, and no live security claims.

## 10. Success and future roadmap
Today: editable install, reproducible offline demo, passing/failing/error exit codes, documented API, unit/integration tests, CI configuration and review-ready public repo; release only if tests run and pass. Later: real adapter SDK with explicit authorization, normalized trace testing, comparison across agent versions, evidence provenance, RAG/MCP contract fixtures, redacted traces, plugin compatibility and authorized controlled security suites. See COMMUNITY_BACKLOG.md for independently scoped contributions. Measure genuine adoption through feedback, independent merged contributions and repeat contributors; never treat eligibility or PR volume as engineering quality.
