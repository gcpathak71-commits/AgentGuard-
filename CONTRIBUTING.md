# Contributing

AgentGuard welcomes independently authored changes that solve a documented need.
The project uses the [MIT license](LICENSE). Read its terms before submitting code.
Do not interpret internal agent roles as independent community contributors.

1. Read README, [security boundaries](SECURITY.md), and the reviewed
   [community backlog](COMMUNITY_BACKLOG.md). Discuss new interfaces before implementation.
2. Fork and clone this repository and create a focused branch.
3. Create a Python 3.11+ environment and run `python -m pip install -e ".[dev]"`.
4. Reproduce the issue with synthetic fixtures; add regression coverage and a focused fix.
5. Run `python -m ruff check .`, `python -m ruff format --check .`,
   `python -m pytest -q`, `python -m pip check`, and `python -m build`.
6. Open a pull request with the problem, changed behavior, measured test results,
   limitations and related issue. Respond constructively to review.

New checks require exact parameter validation, positive/negative/error tests, stable
reason codes, documentation and content-free evidence. Registration happens in trusted
Python code; suite files never import plugins. Keep source typed and dependencies small.
Test fixtures must remain inert, bounded and synthetic. Core tests must not need network
access, credentials, or third-party accounts. Build/install steps may download dependencies.

AI assistance is allowed when disclosed and understood by the author, who remains
responsible for correctness, provenance and review. Never fabricate authors, metrics,
test results, contributor activity, or trivial PR quotas. Do not submit secrets or raw
private traces. Human maintainers review and approve merges; nothing auto-merges.

Suggested issue labels: `bug`, `enhancement`, `documentation`, `help wanted`,
`good first issue` (only with clear scope and prerequisites), and `blocked`.
Security labels are for non-sensitive coordination only; see the private reporting policy.

See [the conduct draft](CODE_OF_CONDUCT.md). Maintainer contacts and public contribution
channels must be configured before launch. No fabricated contact details are supplied.
