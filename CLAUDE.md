# claim-verifier

Python tool that checks research claims and quotes against arXiv abstracts.
Keep code simple and explain design choices in plain words.

Rules:
- Never put a made-up arXiv id or quote into data/ or docs. Every citation must pass `verify.check_citation`.
- Never invent sources. Every claim needs a verified source (URL/DOI + access date).
- Do not invent evaluation numbers; results come only from actually running the eval.
- Tests: `pytest`. Keep the deterministic checker free of LLM calls.
- Log notable failures and fixes in docs/decisions.md.

## Private material
- The repo is public: never commit or quote personal data, private drafts or private notes in tracked files, issues or PRs.
- Private notes live in the git-ignored `basvuru/` folder. If it exists, read `basvuru/CLAUDE.md` first and follow it.
