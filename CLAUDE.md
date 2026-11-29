# claim-verifier

Scholarship portfolio project for Kerem (Constructor University CS application, deadline 1 Feb 2027).
Kerem directs AI agents and does not write code by hand: keep code simple and explain design choices in plain words.

Rules:
- Never put a made-up arXiv id or quote into data/ or docs. Every citation must pass `verify.check_citation`.
- Do not invent evaluation numbers; results come only from actually running the eval.
- Tests: `pytest`. Keep the deterministic checker free of LLM calls.
- Log notable failures and fixes in docs/decisions.md (becomes the "what went wrong" note for the application).
