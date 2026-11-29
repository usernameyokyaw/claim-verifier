"""The comparison point: one model, one prompt, no tools, no checker.

Its citations are checked afterwards with the same code checker, so we can
count how many it made up.
"""
from __future__ import annotations

from .agents import LABELS, Library
from .llm import LLM, parse_json
from .verify import Citation, check_citation

PROMPT = """Decide whether this research claim is supported, contradicted, or has no
evidence in the arXiv literature. Cite arXiv papers with a sentence quoted from
their abstract. Reply with JSON only:
{"label": "supported|contradicted|no_evidence", "citations": [{"arxiv_id": "...", "quote": "..."}]}"""


def baseline_claim(claim: str, llm: LLM, library: Library) -> dict:
    out = parse_json(llm.ask(PROMPT, f"Claim: {claim}"))
    label = out.get("label") if out.get("label") in LABELS else "no_evidence"
    cites = out.get("citations", []) or []
    checks = [check_citation(Citation(str(c.get("arxiv_id", "")), str(c.get("quote", ""))), library) for c in cites]
    return {
        "label": label,
        "citations": [{**c, "check": r.reason, "ok": r.ok} for c, r in zip(cites, checks)],
    }
