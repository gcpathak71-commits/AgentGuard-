# ADR-0001: Offline framework trace import

Status: PROPOSED — maintainer decision required before runtime implementation.
Related: AG-30 / issue19; dependency AG-18 / issue11 (still open).

Requester decision: submit a design-only draft PR pending AG-18 approval. No runtime
implementation or normalized-contract approval is implied by this decision.

## Context and decision gate

The repository currently has only the mock adapter. No normalized trace contract or framework
importer exists. AG-30 explicitly depends on an agreed AG-18 contract and framework selection
based on actual demand. No demand evidence or framework preference was supplied in this request.
LangChain Core is a candidate for review, not an assertion of adoption or broad compatibility.
This ADR does not unblock AG-18, implement runtime behavior or close AG-30 by itself.

Maintainer must choose either:
1. Publish this as a draft design PR; wait for AG-18 contract and framework approval.
2. Explicitly approve the narrowly scoped normalized envelope below as the shared initial
   AG-18 contract, approve the LangChain candidate, and authorize the bounded implementation.

No new runtime dependency or modification of existing Suite/Case/report schemas is proposed.

## Proposed normalized contract (requires AG-18 approval)

An inert JSON object with exactly `schema_version: 1`, `case_id` matching existing identifier
rules, and `result` conforming to AgentResult (`output`, ordered ToolCall metadata,
optional declared latency_ms). This is a single completed result per fixture, not a chat
session executor. Persisted traces must use this explicit version. Unknown fields reject.
Missing output rejects; empty output is a valid completed response. Missing latency remains
None and the existing latency evaluator returns ERROR. No timing is inferred or fabricated.

The importing SDK function returns this typed envelope. Users explicitly attach result to a
Case's mock_result and use the existing runner/mock adapter for evaluation. Existing report
adapter label remains mock: it describes replay, not authenticated framework provenance.
No raw message/provenance or source-version data is automatically copied to report fields.

## Proposed framework surface

Candidate: a documented, versioned JSON projection of a completed LangChain Core AIMessage,
using `content` (string only) and ordered normalized `tool_calls` (name, args object, id).
`args` maps to ToolCall.arguments. Tool call IDs must be valid nonempty bounded strings and
unique within the imported message; IDs are validated then discarded from normalized results.
Tool names and argument values remain inert data, never resolved to Python callables.

Wrapper fields: `schema_version: 1`, `framework: "langchain-core"`, `format_version: 1`,
`case_id`, `message`, optional nonnegative finite `latency_ms`. The wrapper describes the
AgentGuard import format version, not arbitrary LangChain package version compatibility.
The exporter/fixture producer explicitly projects supported fields; this is not advertised as
accepting arbitrary raw dumps, framework objects, serialized constructors or LangSmith traces.

The message object accepts exactly `content` and `tool_calls`; each call accepts exactly
`name`, `args`, `id`. Empty calls accepted. No coercion of numeric strings, bool-as-numbers,
JSON-encoded arguments, multimodal content lists, chunks, invalid_tool_calls or provider-specific
payloads. Unsupported data rejects with a fixed safe error rather than being silently dropped.

Before implementation, record a specific producer/library version in fixture provenance docs
and verify its projection using only locally constructed AIMessage objects. A no-provider,
optional developer validation command may confirm provenance; the importer never imports
LangChain or executes deserialization. No claim of support for untested releases.

## Threat and privacy boundaries

Untrusted: JSON bytes, field strings, arguments and file paths. Trusted: AgentGuard package,
explicitly supplied developer code and the existing local adapter. Limits: file <=256KiB,
whole input depth<=16, JSON node/collection/string limits from validate_json, output<=16000,
<=100 calls and names<=128. Reject duplicate keys, invalid UTF-8, nonfinite values, extra fields,
unsupported versions and malformed/missing data before runner execution. Read at most limit+1.

No eval/exec/pickle, dynamic import from input, framework deserializer, sockets, subprocesses,
providers, tool invocation, external refs or automatic path discovery. The importer accepts
an explicitly selected local .json file or an already parsed typed object, not URLs.

Fixed public errors must not include parser/exception text, source paths, output, arguments,
canaries or credentials. Do not print or persist imported raw data. Reports must continue
through write_json_report and retain its redaction policy. Literal canary matching is not a
complete secret detector; use synthetic data only. No sandbox/security certification claim.

## Proposed implementation boundaries (after approval)

- `adapters/traces.py`: versioned normalized envelope and explicit .json loader with safe errors.
- `adapters/langchain_trace.py`: strict supported-projection models and pure conversion.
- Explicit SDK imports only; no plugin discovery, new CLI/web route or global adapter selection.
- Tests/fixtures/framework-traces: synthetic positive and rejection fixtures, provenance guide.
- Docs: mapping table, unsupported inputs, use with existing Case/run_suite and report privacy.

Do not implement another framework, provider SDK, streaming merger, timing inference or tool
execution. Future AG-18 changes need explicit compatibility review, not parallel shadow formats.

## Required tests and acceptance plan

1. Positive fixtures: text-only response, empty completed response, ordered repeated tool names
   with distinct IDs, nested Unicode arguments, missing declared latency and exact limits.
2. Versioning: both envelope versions, unknown framework/format/version and required fields.
3. Parsing: duplicate keys, malformed JSON, nonfinite/negative/bool latency, oversize/deep input,
   invalid encoding, unsupported content blocks/chunks, nonobject args and duplicate tool IDs.
4. Normalized parity: pure projection matches hand-built AgentResult; ordering preserved and
   mutation of returned data cannot change input fixtures. No inferred output or timing.
5. No-execution: monkeypatch socket/subprocess/framework import/deserialization entry points to
   fail if called; import inert instructions/tool names successfully without invoking them.
6. End-to-end: attach imported result to a Case with existing checks, assert PASS/FAIL/ERROR
   including missing latency ERROR, and verify raw data/canaries absent from persisted reports.
7. Invalid import never reaches the adapter; existing suites, CLI0/1/2 and report schema unchanged.
8. Repeatability excluding elapsed_ms; package and clean install checks; full regression suite.

No tests are claimed executed for an importer that has not been implemented. Design-only PR
validation consists of source review, reference checks and documentation/lint checks.

## Sources reviewed

- https://reference.langchain.com/python/langchain-core/messages/base/message_to_dict
- https://reference.langchain.com/python/langchain-core/messages/ai/AIMessage
- Existing AgentGuard AgentResult, ToolCall, strict loader, runner and report writer.

These references inform the candidate projection. They do not establish a supported package
version; producer validation and maintainer approval are explicit implementation gates.

## Review checklist

- [ ] AG-18 owner agrees the normalized envelope and compatibility policy.
- [ ] Maintainer selects framework based on a concrete use case (or approves a limited pilot).
- [ ] Maintainer approves the projection, data loss/rejection policy and missing evidence semantics.
- [ ] Fixture producer version and local provenance validation command recorded.
- [ ] Threat/privacy limits and no-execution tests reviewed.
- [ ] Runtime implementation separately reviewed before marking AG-30 complete.

AI assistance: design drafted with Codex at the requester's direction. This is not an
independently authored community contribution claim or approval from another maintainer.
