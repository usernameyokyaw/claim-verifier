"""Run the multi-agent system and the single-model baseline on the test set.

Usage:  ANTHROPIC_API_KEY=... python scripts/run_eval.py [--limit N]
Writes results/run-<timestamp>.json and prints a summary table.
The numbers in the README must come from this script, never typed by hand.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from claim_verifier.agents import verify_claim
from claim_verifier.arxiv_client import ArxivClient
from claim_verifier.baseline import baseline_claim
from claim_verifier.llm import get_llm

ROOT = Path(__file__).resolve().parent.parent


def summarise(rows: list[dict]) -> dict:
    n = len(rows)
    out = {}
    for system in ("agents", "baseline"):
        correct = sum(r[system]["label"] == r["gold"] for r in rows)
        if system == "agents":
            proposed = sum(len(r["agents"]["verified"]) + len(r["agents"]["rejected"]) for r in rows)
            bad = sum(len(r["agents"]["rejected"]) for r in rows)
            shown_bad = 0  # rejected citations never reach the final answer
        else:
            proposed = sum(len(r["baseline"]["citations"]) for r in rows)
            bad = sum(not c["ok"] for r in rows for c in r["baseline"]["citations"])
            shown_bad = bad
        out[system] = {
            "accuracy": f"{correct}/{n}",
            "citations_proposed": proposed,
            "citations_failing_check": bad,
            "bad_citations_in_final_answer": shown_bad,
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    claims = [json.loads(l) for l in (ROOT / "data/claims.jsonl").read_text().splitlines() if l.strip()]
    claims = claims[: args.limit] if args.limit else claims
    llm, lib = get_llm(), ArxivClient()

    rows = []
    for c in claims:
        t0 = time.time()
        a = verify_claim(c["claim"], llm, lib)
        b = baseline_claim(c["claim"], llm, lib)
        rows.append({
            "id": c["id"], "claim": c["claim"], "gold": c["label"],
            "agents": {k: a.get(k) for k in ("label", "reasoning", "verified", "rejected", "round", "trace")},
            "baseline": b,
            "seconds": round(time.time() - t0, 1),
        })
        print(f"{c['id']}: gold={c['label']:<12} agents={a.get('label'):<12} baseline={b['label']}")

    summary = summarise(rows)
    out_dir = ROOT / "results"
    out_dir.mkdir(exist_ok=True)
    path = out_dir / f"run-{time.strftime('%Y%m%d-%H%M%S')}.json"
    path.write_text(json.dumps({"backend": type(llm).__name__, "model": llm.model, "summary": summary, "rows": rows}, indent=2))
    print(json.dumps(summary, indent=2))
    print(f"saved {path}")


if __name__ == "__main__":
    main()
