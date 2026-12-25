# Architecture

AgentGuard v0.1 evaluates inert, synthetic local fixtures. CLI → strict loader → runner → trusted adapter → pure evaluator registry → case aggregation → redacted JSON report.

The contracts in `AgentGuard_JCode/PROJECT_SPEC.md` sections 6–8 are frozen for this implementation. Python 3.11+ and a src package layout are required. JSON and YAML inputs are bounded to 256 KiB and depth 16; schemas reject unknown fields, duplicate identifiers, unsafe YAML, and invalid numeric values. Check-specific validation happens before adapter execution.

The loader uses a content-addressed, process-local cache for parsed suite models,
bounded to 16 entries and 1 MiB of source data. Registry checks still run for each
load; adapters and evaluators always run for each audit. The CLI `--no-cache` flag
bypasses it. Browser uploads bypass the cache to avoid retaining uploaded fixture
contents after the request.

`run_suite` preserves case/check order. Ordinary adapter or evaluator exceptions become safe ERROR verdicts. ERROR dominates FAIL; FAIL dominates PASS. Report counts count cases. Fixture latency is declared data, while elapsed_ms measures harness execution.

Adapters and registered evaluators are trusted Python code, not a sandbox. Fixtures never cause imports, subprocesses, tools, or network calls. Eight builtins use literal output matching and tool metadata. Reports expose identifiers and safe scalar evidence; authors must keep names and identifiers non-sensitive.

Planning files remain unchanged in AgentGuard_JCode. Codex native workers replace JCode session mechanics. Local verification is separate from public publication, license approval, and remote CI.
