# Security policy

AgentGuard v0.1 is a local release candidate, not a published supported release.
No security certification, protection guarantee, or complete detection claim is made.

The harness evaluates inert local synthetic fixtures. Tool calls are metadata and are
never executed. Exact substring checks cannot detect all disclosure, prompt injection,
semantic errors or malicious behavior. Tool-name checks do not authorize real tools or
validate argument semantics. Latency values are fixture declarations. Trusted Python
adapters and evaluators run with your process permissions; there is no sandbox or
forced timeout isolation. Do not load untrusted Python plugins.

JSON/YAML fixtures are bounded and strictly validated; YAML aliases, unsafe tags and
duplicate keys are rejected. Reports omit raw inputs, outputs, arguments, check values
and exception text. Identifiers and suite names remain visible; choose non-sensitive
names. Use only synthetic markers and authorized data. Do not supply real secrets.

## Reporting vulnerabilities

Use [GitHub private vulnerability reporting](https://github.com/kanishkksinghh/AgentGuard-/security/advisories/new). It is enabled for this repository. Do not disclose sensitive vulnerability details, private traces or credentials in public issues. No response-time guarantee is offered.

Reports should include the version, minimal synthetic reproduction, observed and
expected behavior, impact, and any proposed mitigation. Test only authorized local
fixtures and coordinate disclosure with the maintainer.

CI runs unprivileged pull-request jobs with read-only repository permissions and no
publication credentials. The owner selected MIT and authorized the initial repository push. Verify actual remote CI before tagging a release.
