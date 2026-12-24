# Offline SDK walkthrough

The [notebook](sdk_walkthrough.ipynb) demonstrates loading fixtures, running evaluations,
asserting PASS/FAIL/ERROR, inspecting safe results and saving redacted JSON reports.
No provider accounts, network calls or actual tools are used during execution.

## Setup and launch

From the repository root, create/activate a Python 3.11+ virtual environment and install:

```sh
python -m pip install -e ".[dev]"
```

Notebook tooling is optional, installed separately, not a runtime or core CI dependency:

```sh
python -m pip install jupyterlab ipykernel
python -m jupyter lab examples/notebooks/sdk_walkthrough.ipynb
```

Select the kernel belonging to the environment where you installed AgentGuard. Start with a
fresh kernel and Run All. The root-discovery cell supports launching from the repository root,
`examples`, or `examples/notebooks`. It reports an error for unrelated directories; no local
absolute path is embedded. Install steps may use the network; fixture execution does not.

Reports go to `reports/notebook` under the repository root (ignored by Git). They contain IDs,
verdicts and safe evidence, not raw fixture payloads. Choose synthetic names/IDs too.
Declared `latency_ms` is fixture data; `elapsed_ms` is harness runtime. Missing latency yields
ERROR when checked, while an ordinary mismatch yields FAIL. Neither is disguised as PASS.

## Run without Jupyter

```sh
python examples/notebooks/sdk_walkthrough.py --out-dir reports/notebook
```

The companion locates fixtures relative to its own file and can also be called by absolute path
from another working directory. It returns process exit 0 when all three *expected* verdicts
are observed; the deliberately failing/error cases are demonstrations, not script failures.
This script is not the `agentguard run` CLI, whose evaluation exits remain 0/1/2.

The companion smoke test uses temporary output directories. It does not prove notebook execution.
Before a PR, separately execute the notebook in a clean kernel, record the environment/command
and result, then clear outputs and execution counts before committing. Never commit machine
paths, credentials, or fabricated timings. See the PR validation notes for actual execution evidence.

## Recorded notebook review

The notebook was separately opened with nbformat and executed through nbclient in a fresh
ipykernel using a temporary kernel specification and `examples/notebooks` as the working
directory. All five code cells completed without cell errors; PASS/FAIL/ERROR and redacted files
were asserted. The committed source was checked again for empty outputs and null execution
counts. Review environment: Python 3.13.7, nbclient 0.11.0, ipykernel 7.3.0, nbformat 5.11.1.
The optional harness is reproducible with `python tools/review_sdk_notebook.py`; it requires
nbclient, nbformat and ipykernel in your review environment, not in core CI.
