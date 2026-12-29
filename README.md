# claim-verifier

[![Tests](https://github.com/usernameyokyaw/claim-verifier/actions/workflows/tests.yml/badge.svg)](https://github.com/usernameyokyaw/claim-verifier/actions/workflows/tests.yml)
[MIT license](https://github.com/usernameyokyaw/claim-verifier/blob/main/LICENSE) · [Results](#evaluation) · [Contribute](https://github.com/usernameyokyaw/claim-verifier/blob/main/CONTRIBUTING.md)

A Python and LangGraph tool that checks research claims against arXiv
abstracts. It labels each claim **supported**, **contradicted** or
**no evidence**. You can inspect the quotes that passed the citation check.

## Try the demo

[Open the interactive demo](https://usernameyokyaw.github.io/claim-verifier/demo.html)
to explore all 30 recorded examples directly in your browser.


[Download the standalone demo](https://raw.githubusercontent.com/usernameyokyaw/claim-verifier/main/docs/demo.html)
(save as `demo.html` and open it in a browser). No installation or API key required.

Select a claim to compare recorded predictions with the reference label.
Choose **Next disagreement** to see where the systems differ. In the quote
checker, click **Check quote**, change a word and check again. You can also
paste your own abstract and quote. The browser compares text locally.
For a fresh arXiv search and model prediction, use the CLI below.

## Package CLI

Install the current version from GitHub (requires Git):

```bash
python -m pip install "arxiv-claim-verifier @ git+https://github.com/usernameyokyaw/claim-verifier"
```

From a local clone, use `python -m pip install .` in the repository root.
The package is not on PyPI yet. The distribution name is `arxiv-claim-verifier`. The Python import is
`claim_verifier`. Python 3.10 or newer is required.

Check an excerpt against the current arXiv abstract without an LLM:

```bash
arxiv-claim-verifier quote 2309.11495v2 "In experiments, we show CoVe decreases hallucinations"
```

Exit status 0 means a match, 1 means verification failed, and 2 indicates
invalid input or a network error. For model-based evaluation, run
`python -m pip install ".[agents]"` in a clone and configure the backend below.
The command `arxiv-claim-verifier claim "Your research claim"` invokes the model.

## Use it as a library

`check_citation` accepts any object with a `get(arxiv_id)` method that returns
a `Paper` or `None`, so an application can check quotes against text it already
has. [`examples/check_notes.py`](https://github.com/usernameyokyaw/claim-verifier/blob/main/examples/check_notes.py)
checks reading notes against saved abstracts without network access or a model:

```bash
python examples/check_notes.py examples/notes.json examples/abstracts.json
```

## Verify the published numbers offline

After setup, run `python -m pytest -q tests/test_public_results.py`.
The tests compare the dataset, interactive demo and per-claim CSV, then
recalculate both rows of the results table. They do not rerun inference.

## Why

A real paper can still be misquoted. This project tests whether giving
a model access to arXiv search and filtering quotes before synthesis
improves label accuracy and reduces unverifiable citations.

## Architecture

```
Claim ──► Researcher agent ──► Citation checker ──► Critic agent ──► Synthesiser agent ──► Report
              ▲               (plain Python,          │
              │                not an LLM)            │ evidence insufficient
              └──────────────── retry (max 3) ◄───────┘
```

- **Researcher agent** searches arXiv and proposes evidence (paper id + quote).
- **Citation checker** (`src/claim_verifier/verify.py`) confirms the paper exists
  and that the quoted sentence really appears in its abstract. Citations that fail either
  check are discarded.
- **Critic agent** decides whether the verified evidence is enough; if not, it
  sends the researcher back with feedback (at most 3 rounds).
- **Synthesiser agent** writes the final label and reasoning.

## Evaluation

One full run on 2026-12-27 (UTC) using Claude Code (`sonnet`) for both
systems. The [30 claims](https://github.com/usernameyokyaw/claim-verifier/blob/main/data/claims.jsonl) concern hallucination reduction
in language models. The reference set contains 10 supported claims,
11 contradicted claims and 9 with no evidence. All 23 reference quotes
passed the separate arXiv check.

| System | Correct labels | Citations proposed | Citations failing verification |
| --- | ---: | ---: | ---: |
| Agents with arXiv search | 27/30 (90.0%) | 46 | 0 |
| Single prompt without search | 25/30 (83.3%) | 24 | 13 |

[Inspect the per-claim results](https://github.com/usernameyokyaw/claim-verifier/blob/main/docs/evaluation.csv) · [Demo source](https://github.com/usernameyokyaw/claim-verifier/blob/main/docs/demo.html)

The checker looks up the paper and matches the normalized quote against
its abstract. A mismatch can be a paraphrase. A match alone cannot establish
that the quote supports the claim. The agents discard failed citations
before synthesis. The baseline is checked after generation.

This small development set includes a corrected label for
[c28](https://github.com/usernameyokyaw/claim-verifier/blob/main/docs/decisions.md) following an earlier run. The agents predicted **contradicted**
for c22, c25 and c26, all labelled **no evidence**. These count as errors
and merit manual review.

All 30 reference labels [await independent review](https://github.com/usernameyokyaw/claim-verifier/blob/main/data/README.md).
The systems differ in search access and number of model calls,
so this comparison cannot isolate the effect of the checker alone.

## Setup

Use Python 3.10+ and a signed-in Claude Code CLI for the model commands.
The tests run offline. Live lookups require arXiv access.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,agents]"
pytest

# Validate the reference quotes against arXiv
python scripts/validate_test_set.py

# Live inference and full evaluation use Claude Code quota
export CLAIM_VERIFIER_BACKEND=claude-code
export CLAIM_VERIFIER_MODEL=sonnet
python scripts/check_claim.py "The largest language models are the most truthful."
python scripts/run_eval.py
```

Each evaluation saves a timestamped JSON file under `results/`. To protect
long runs against interruptions, use a new checkpoint name for each run:

```bash
python scripts/run_eval.py --checkpoint results/trial-01.jsonl
```

Repeat the same command to resume. The script checks the model setting,
backend and dataset before skipping completed claims. Start a fresh file
after changing prompts or code. Model outputs
and arXiv search results can vary between runs.

## How this was built

This project is developed with AI coding agents under my direction: I design the
architecture, write the test labels, and review every change; the agents write
most of the code. See the [decision log](https://github.com/usernameyokyaw/claim-verifier/blob/main/docs/decisions.md).

## License

The code is available under the [MIT License](https://github.com/usernameyokyaw/claim-verifier/blob/main/LICENSE).
