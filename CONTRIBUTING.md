# Contributing

## Review a claim

Start with [c22, c25 or c26](docs/evaluation.csv). For each, the agents
returned **contradicted** while the reference says **no evidence**.
Open [the demo](docs/demo.html) locally, select the claim and follow
the agent's arXiv links. Check whether the paper actually addresses
the same method, population and outcome.

[Open a label review](https://github.com/usernameyokyaw/claim-verifier/issues/new?template=label-review.yml)
with the claim ID, proposed label, arXiv version, exact abstract sentence
and your reasoning. A reason to keep the existing label is useful too.
Please omit credentials, private data and unrelated model logs.

## Change code

Use Python 3.10+ in a virtual environment. From the repository root:

```sh
python -m pip install -e ".[dev,agents]"
python -m pytest -q
```

Tests use scripted model responses and local fixtures. Include a regression
test with fixes. In a pull request, explain what changed, how you tested
it and whether it affects published results. Keep the deterministic
citation checker independent of model calls.

For dataset changes, follow the [label definitions](data/README.md).
Explain any correction in the decision log. Keep the original results
identifiable and disclose any rescoring. Never adjust labels just to
match predictions.
