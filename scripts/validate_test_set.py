"""Check every citation in data/claims.jsonl against the real arXiv API.

Run:  python scripts/validate_test_set.py [path]
Exits with code 1 if any citation fails or the file breaks the schema.
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

from claim_verifier.arxiv_client import ArxivClient
from claim_verifier.verify import Citation, check_citation

LABELS = {"supported", "contradicted", "no_evidence"}


def main(path: str = "data/claims.jsonl") -> int:
    client = ArxivClient()
    failures = 0
    checked = 0
    labels = Counter()
    for line_no, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        labels[row["label"]] += 1
        if row["label"] not in LABELS:
            print(f"FAIL {row['id']}: unknown label {row['label']!r}")
            failures += 1
        # supported/contradicted need evidence; no_evidence must have none
        if (row["label"] == "no_evidence") != (not row["evidence"]):
            print(f"FAIL {row['id']}: evidence does not match label {row['label']}")
            failures += 1
        for ev in row["evidence"]:
            result = check_citation(Citation(ev["arxiv_id"], ev["quote"]), client)
            checked += 1
            if not result.ok:
                print(f"FAIL {row['id']} {ev['arxiv_id']}: {result.reason}")
                failures += 1
            time.sleep(3)  # arXiv asks for at most one request every 3 seconds
    print(f"labels: {dict(labels)}")
    print(f"citations checked: {checked}, failures: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
