# Reviewed community backlog

Published tasks are linked below; other entries remain planning drafts. Internal agent work is one development effort. Recheck against the final tree before publication. Start with 6–8 reviewed tasks according to maintainer capacity. No contributor or adoption claims.

## Published issue index

The original starter issues are #1–3. The following 21 intermediate/advanced issues are now live; dependent work is marked blocked. Comment before starting to coordinate with maintainers.

- [#4: AG-11 — Suite JSON Schema export](https://github.com/kanishkksinghh/AgentGuard-/issues/4)
- [#5: AG-12 — JUnit XML exporter](https://github.com/kanishkksinghh/AgentGuard-/issues/5)
- [#6: AG-13 — Markdown report exporter](https://github.com/kanishkksinghh/AgentGuard-/issues/6)
- [#7: AG-14 — Exact response evaluator](https://github.com/kanishkksinghh/AgentGuard-/issues/7)
- [#8: AG-15 — Tool sequence evaluator](https://github.com/kanishkksinghh/AgentGuard-/issues/8)
- [#9: AG-16 — Tool argument schema evaluator](https://github.com/kanishkksinghh/AgentGuard-/issues/9)
- [#10: AG-17 — Configurable evidence budget](https://github.com/kanishkksinghh/AgentGuard-/issues/10)
- [#11: AG-18 — Normalized trace fixture import](https://github.com/kanishkksinghh/AgentGuard-/issues/11)
- [#12: AG-19 — Case filtering](https://github.com/kanishkksinghh/AgentGuard-/issues/12)
- [#13: AG-20 — Report comparison SDK](https://github.com/kanishkksinghh/AgentGuard-/issues/13)
- [#14: AG-21 — Dependency lock policy](https://github.com/kanishkksinghh/AgentGuard-/issues/14)
- [#15: AG-23 — Property-based parser tests](https://github.com/kanishkksinghh/AgentGuard-/issues/15)
- [#16: AG-27 — Plugin API versioning](https://github.com/kanishkksinghh/AgentGuard-/issues/16)
- [#17: AG-28 — Adapter timeout isolation](https://github.com/kanishkksinghh/AgentGuard-/issues/17)
- [#18: AG-29 — MCP trace importer](https://github.com/kanishkksinghh/AgentGuard-/issues/18)
- [#19: AG-30 — Framework trace importer](https://github.com/kanishkksinghh/AgentGuard-/issues/19)
- [#20: AG-31 — Regression snapshot format](https://github.com/kanishkksinghh/AgentGuard-/issues/20)
- [#21: AG-32 — Opt-in redacted trace storage](https://github.com/kanishkksinghh/AgentGuard-/issues/21)
- [#22: AG-33 — Controlled provider adapter](https://github.com/kanishkksinghh/AgentGuard-/issues/22)
- [#23: AG-34 — Multi-report comparison dashboard](https://github.com/kanishkksinghh/AgentGuard-/issues/23)
- [#24: AG-35 — Robustness fixture pack](https://github.com/kanishkksinghh/AgentGuard-/issues/24)

## Review of all 36 original proposals

- AG-01: retired from open backlog — covered by case-format guide and validated examples. See release evidence for execution status.
- AG-02: retired from open backlog — covered by verified Windows installation and execution. See release evidence for execution status.
- AG-03: retired from open backlog — covered by empty-list evaluator regressions. See release evidence for execution status.
- AG-04: retired from open backlog — covered by CLI exit-code documentation. See release evidence for execution status.
- AG-05: retired from open backlog — covered by Unicode redaction regressions. See release evidence for execution status.
- AG-06: retained — Report JSON Schema.
- AG-07: retired from open backlog — covered by CLI help and error behavior. See release evidence for execution status.
- AG-08: merged into AG-13 acceptance criteria; no duplicate issue.
- AG-09: retained — SDK notebook walkthrough.
- AG-10: retired from open backlog — covered by nested input validation regressions. See release evidence for execution status.
- AG-11: retained — Suite JSON Schema export.
- AG-12: retained — JUnit XML exporter.
- AG-13: retained — Markdown report exporter.
- AG-14: retained — Exact response evaluator.
- AG-15: retained — Tool sequence evaluator.
- AG-16: retained — Tool argument schema evaluator.
- AG-17: retained — Configurable evidence budget.
- AG-18: retained — Normalized trace fixture import.
- AG-19: retained — Case filtering.
- AG-20: retained — Report comparison SDK.
- AG-21: retained — Dependency lock policy.
- AG-22: completed — all six platform jobs passed on the initial implementation; no redundant issue was opened.
- AG-23: retained — Property-based parser tests.
- AG-24: retired from open backlog — covered by adapter/evaluator failure tests. See release evidence for execution status.
- AG-25: retained — Synthetic benchmark fixture pack.
- AG-26: retained — Report integrity design.
- AG-27: retained — Plugin API versioning.
- AG-28: retained — Adapter timeout isolation.
- AG-29: retained — MCP trace importer.
- AG-30: retained — Framework trace importer.
- AG-31: retained — Regression snapshot format.
- AG-32: retained — Opt-in redacted trace storage.
- AG-33: retained — Controlled provider adapter.
- AG-34: partially completed — single-suite browser console exists; multi-report comparison remains open.
- AG-35: retained — Robustness fixture pack.
- AG-36: deferred — GapFinder interoperability proposal.

## Actionable remaining drafts

### AG-06 — Report JSON Schema (Beginner)

Problem: Consumers need a machine-readable versioned report contract.

Scope: Export and document report schema without exposing fixture fields.

Prerequisites: Public report models.

Acceptance and required verification: Validate all three example reports and reject malformed counts/statuses.

Human review required; include docs, scoped changes, and regression evidence.

### AG-09 — SDK notebook walkthrough (Beginner)

Problem: Interactive learners need an executable offline walkthrough.

Scope: Add a short notebook using local synthetic fixtures; no extra runtime requirement.

Prerequisites: SDK quickstart.

Acceptance and required verification: Execute notebook without network; demonstrate PASS/FAIL/ERROR.

Human review required; include docs, scoped changes, and regression evidence.

### AG-11 — Suite JSON Schema export (Intermediate)

Problem: Editors need completion for strict suite files.

Scope: Export versioned schema including check-specific parameter restrictions.

Prerequisites: Pydantic contracts and registry.

Acceptance and required verification: Examples validate; unknown parameters and schema versions reject.

Human review required; include docs, scoped changes, and regression evidence.

### AG-12 — JUnit XML exporter (Intermediate)

Problem: CI users need familiar test result ingestion.

Scope: Optional exporter mapping case statuses and safe reasons.

Prerequisites: Report contract.

Acceptance and required verification: Parse escaped XML; verify totals and ERROR/FAIL semantics, privacy.

Human review required; include docs, scoped changes, and regression evidence.

### AG-13 — Markdown report exporter (Intermediate)

Problem: Local reviewers need a readable portable summary.

Scope: Add optional exporter from report only; no raw payloads.

Prerequisites: Reporting API.

Acceptance and required verification: Golden output, escaping, empty/large report, privacy tests, accessible heading hierarchy and screen-reader-friendly tables.

Human review required; include docs, scoped changes, and regression evidence.

### AG-14 — Exact response evaluator (Intermediate)

Problem: Substring checks cannot assert full response equality.

Scope: Strict exact-match parameters and stable reasons.

Prerequisites: Evaluator extension guide.

Acceptance and required verification: PASS/FAIL/ERROR, Unicode, whitespace and invalid params tests.

Human review required; include docs, scoped changes, and regression evidence.

### AG-15 — Tool sequence evaluator (Intermediate)

Problem: Set checks miss incorrect order.

Scope: Agree contiguous/subsequence semantics, repeated names and empty policy.

Prerequisites: ToolCall and registry.

Acceptance and required verification: Correct/wrong/repeated/missing order and invalid parameter tests.

Human review required; include docs, scoped changes, and regression evidence.

### AG-16 — Tool argument schema evaluator (Intermediate)

Problem: Metadata names alone cannot validate argument shape.

Scope: Offline JSON Schema validation; forbid reference network resolution.

Prerequisites: Dependency review and parameter contract.

Acceptance and required verification: Nested valid/invalid arguments; remote refs disabled; bounded inputs.

Human review required; include docs, scoped changes, and regression evidence.

### AG-17 — Configurable evidence budget (Intermediate)

Problem: Future integrations need explicit report resource limits.

Scope: Design trusted configuration for total report/evidence budgets, preserving redaction.

Prerequisites: Threat model and reporting.

Acceptance and required verification: Boundary limits, malicious evidence and deterministic truncation/error tests.

Human review required; include docs, scoped changes, and regression evidence.

### AG-18 — Normalized trace fixture import (Intermediate)

Problem: Existing synthetic traces require manual fixture conversion.

Scope: Versioned local adapter importing inert normalized messages.

Prerequisites: Adapter API.

Acceptance and required verification: Malformed traces reject; no commands/network; compatibility fixtures.

Human review required; include docs, scoped changes, and regression evidence.

### AG-19 — Case filtering (Intermediate)

Problem: Large suites need selective runs.

Scope: Design ID/tag selection and document unmatched selection behavior.

Prerequisites: Schema compatibility decision.

Acceptance and required verification: Order preserved; duplicate/missing selections and zero-case handling tested.

Human review required; include docs, scoped changes, and regression evidence.

### AG-20 — Report comparison SDK (Intermediate)

Problem: Developers need to identify verdict regressions.

Scope: Compare compatible redacted reports by case/check identifiers.

Prerequisites: Report versioning.

Acceptance and required verification: Added/removed checks, status transitions and version mismatch tests.

Human review required; include docs, scoped changes, and regression evidence.

### AG-21 — Dependency lock policy (Intermediate)

Problem: Version ranges do not ensure identical installs.

Scope: Choose cross-platform lock workflow, update policy and offline guidance.

Prerequisites: Maintainer workflow agreement.

Acceptance and required verification: Fresh Windows/Linux installs from lock pass mandatory gates.

Human review required; include docs, scoped changes, and regression evidence.

### AG-22 — Verify remote platform matrix (Intermediate)

Problem: a configured workflow does not establish Windows/Linux/Python 3.11–3.13 compatibility.

Scope: after owner authorizes push, inspect actual matrix results; fix reproduced platform defects without replacing the existing workflow.

Prerequisites: publication authorization and repository access; existing pinned CI workflow.

Acceptance and required verification: link all six successful OS/Python jobs on the reviewed commit; add regression tests for any discovered defect. Until then, report remote compatibility as unverified.

### AG-23 — Property-based parser tests (Intermediate)

Problem: Handwritten cases leave parser combinations unexplored.

Scope: Bounded generated suites/invalid nested objects; no uncontrolled resources.

Prerequisites: Hypothesis dependency review.

Acceptance and required verification: Deterministic seeds, resource caps, repro for any discovered defect.

Human review required; include docs, scoped changes, and regression evidence.

### AG-25 — Synthetic benchmark fixture pack (Intermediate)

Problem: Users need broader documented regression scenarios.

Scope: Offline fixtures with provenance and hand-calculated expected verdicts.

Prerequisites: Seven checks.

Acceptance and required verification: Expected results verified; label fixture latency honestly; no fabricated performance data.

Human review required; include docs, scoped changes, and regression evidence.

### AG-26 — Report integrity design (Advanced)

Problem: Consumers need a clear integrity boundary for persisted reports.

Scope: Design canonicalization and integration with established cryptographic libraries only.

Prerequisites: Threat model and format version.

Acceptance and required verification: Interoperability and tamper-detection tests; no new cryptographic primitive or attack research.

Human review required; include docs, scoped changes, and regression evidence.

### AG-27 — Plugin API versioning (Advanced)

Problem: Trusted extensions need compatibility guarantees.

Scope: Version registration interface and define supported lifecycle.

Prerequisites: Registry API review.

Acceptance and required verification: Old/new plugin compatibility, duplicate registration and unsupported version tests.

Human review required; include docs, scoped changes, and regression evidence.

### AG-28 — Adapter timeout isolation (Advanced)

Problem: Trusted in-process adapters can block indefinitely.

Scope: Design bounded worker isolation and cancellation; no sandbox claims.

Prerequisites: Cross-platform process lifecycle review.

Acceptance and required verification: Hanging/crashing adapters fail closed without orphan workers.

Human review required; include docs, scoped changes, and regression evidence.

### AG-29 — MCP trace importer (Advanced)

Problem: MCP users need inert message contract evaluation.

Scope: Validate local synthetic protocol traces without connecting a server.

Prerequisites: Protocol/version review.

Acceptance and required verification: Malformed messages and tool normalization tested; network prohibited.

Human review required; include docs, scoped changes, and regression evidence.

### AG-30 — Framework trace importer (Advanced)

Problem: Framework users need normalized local traces.

Scope: Select one framework based on demand and implement offline import.

Prerequisites: AG-18 contract and maintainer agreement.

Acceptance and required verification: Versioned fixtures, missing fields and no-execution integration tests.

Human review required; include docs, scoped changes, and regression evidence.

### AG-31 — Regression snapshot format (Advanced)

Problem: Long-lived suites need explicit snapshot compatibility.

Scope: Define a versioned redacted baseline with migration policy.

Prerequisites: AG-20 comparison design.

Acceptance and required verification: Stable serialization, migrations and incompatible versions tested.

Human review required; include docs, scoped changes, and regression evidence.

### AG-32 — Opt-in redacted trace storage (Advanced)

Problem: Debugging needs may conflict with retention/privacy.

Scope: Threat model and retention/deletion design before implementation.

Prerequisites: Maintainer privacy review.

Acceptance and required verification: Opt-in defaults, permissions and redaction failure tests.

Human review required; include docs, scoped changes, and regression evidence.

### AG-33 — Controlled provider adapter (Advanced)

Problem: Live behavior requires explicit authorization and resource controls.

Scope: Design opt-in interface with mock-only default, costs, timeout and credentials isolation.

Prerequisites: Separate authorization and threat review.

Acceptance and required verification: Mock tests for retries/cancellation/errors; no mandatory network tests.

Human review required; include docs, scoped changes, and regression evidence.

### AG-34 — Multi-report comparison dashboard (Advanced)

Problem: The existing browser console evaluates one suite at a time. Comparing multiple saved reports remains cumbersome.

Scope: Extend the existing console to compare multiple local redacted reports; faithfully show PASS/FAIL/ERROR. Preserve the current single-suite workflow.

Prerequisites: Report compatibility and demand.

Acceptance and required verification: Malformed report rejection, accessibility and status presentation tests.

Human review required; include docs, scoped changes, and regression evidence.

### AG-35 — Robustness fixture pack (Advanced)

Problem: Literal checks cover a narrow set of fictional behaviors.

Scope: Document controlled synthetic scenarios and expected limitations.

Prerequisites: Threat model.

Acceptance and required verification: Hand-verified expected outcomes, provenance and no live target access.

Human review required; include docs, scoped changes, and regression evidence.

### AG-36 — GapFinder interoperability proposal (Deferred)

Problem: No demonstrated interoperability demand exists.

Scope: Collect concrete use case and propose evidence mapping before code.

Prerequisites: User feedback and license review.

Acceptance and required verification: Reviewed mapping and compatibility fixtures if implementation approved.

Human review required; include docs, scoped changes, and regression evidence.

## Participation and roadmap

Beginner candidates: AG-06 and AG-09. Intermediate candidates: AG-11–21, AG-23, AG-25. Advanced work requires interface/threat-model discussion first. Deferred items are not ready to file.

First month: collect real user feedback, improve onboarding, triage and review a small issue batch. Next two months: prioritize importers and comparison tools only with demand. Track actual merged independent human contributions and response times; no fake accounts, manufactured PRs or program eligibility promises.