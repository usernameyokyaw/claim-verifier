"""Summarise several eval runs side by side.

Usage:  python scripts/summarise_runs.py results/run-A.json results/run-B.json ...

The model does not give exactly the same answers every time, so one run can
be lucky or unlucky. This prints each run and the mean, so the numbers we
report are not cherry-picked. It only reads the files; it never recomputes
labels.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def correct_count(accuracy: str) -> tuple[int, int]:
    """'29/30' -> (29, 30)"""
    right, total = accuracy.split("/")
    return int(right), int(total)


def main(paths: list[str]) -> int:
    if not paths:
        print(__doc__)
        return 1
    runs = [(Path(p).name, json.loads(Path(p).read_text())) for p in paths]

    for system in ("agents", "baseline"):
        print(f"\n== {system}")
        print(f"{'run':<26} {'accuracy':>9} {'proposed':>9} {'failing':>8}")
        rates, proposed_total, failing_total = [], 0, 0
        for name, run in runs:
            s = run["summary"][system]
            right, total = correct_count(s["accuracy"])
            rates.append(right / total)
            proposed_total += s["citations_proposed"]
            failing_total += s["citations_failing_check"]
            print(f"{name:<26} {s['accuracy']:>9} {s['citations_proposed']:>9} {s['citations_failing_check']:>8}")
        mean = sum(rates) / len(rates)
        print(f"{'mean accuracy':<26} {mean:>9.1%}")
        print(f"{'total':<26} {'':>9} {proposed_total:>9} {failing_total:>8}")

    # Claims where the runs did not all give the same label
    print("\n== claims where runs disagree")
    by_claim: dict[str, dict] = {}
    for _, run in runs:
        for row in run["rows"]:
            entry = by_claim.setdefault(row["id"], {"gold": row["gold"], "agents": [], "baseline": []})
            entry["agents"].append(row["agents"]["label"])
            entry["baseline"].append(row["baseline"]["label"])
    found = False
    for cid, e in by_claim.items():
        if len(set(e["agents"])) > 1 or len(set(e["baseline"])) > 1:
            found = True
            print(f"{cid}: gold={e['gold']}  agents={e['agents']}  baseline={e['baseline']}")
    if not found:
        print("none")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
