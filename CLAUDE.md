# claim-verifier

Scholarship portfolio project for Kerem (Constructor University CS application, deadline 1 Feb 2027).
Kerem directs AI agents and does not write code by hand: keep code simple and explain design choices in plain words.

Rules:
- Never put a made-up arXiv id or quote into data/ or docs. Every citation must pass `verify.check_citation`.
- Do not invent evaluation numbers; results come only from actually running the eval.
- Tests: `pytest`. Keep the deterministic checker free of LLM calls.
- Log notable failures and fixes in docs/decisions.md (becomes the "what went wrong" note for the application).

## Scholarship application (burs)
This project is also Kerem's university scholarship project. The owner speaks Turkish: reply to Kerem in Turkish.
- Application material lives in the git-ignored `basvuru/` folder. For application work, read `basvuru/README.md` and `basvuru/KARARLAR.md` first.
- The repo is public: never commit or quote personal application data (university, deadlines, drafts, personal notes) in tracked files, issues or PRs.
- Never invent sources. Every claim needs a verified source (URL/DOI + access date), otherwise mark it "(teyit edilmeli)".
- Follow the university's academic-integrity and AI-use disclosure rules.
- Skills (in `.claude/skills/`): kaynak-arastirma, kaynak-dogrulama, basvuru-metni, burs-takvim.
