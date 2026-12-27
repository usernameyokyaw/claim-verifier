"""Audit the published snapshot without a model, API credentials or network."""
import csv
import json
from collections import Counter
from pathlib import Path

from claim_verifier.arxiv_client import is_valid_id_format

ROOT = Path(__file__).resolve().parents[1]
LABELS = {"supported", "contradicted", "no_evidence"}


def test_reference_data():
    claims = list(map(json.loads, (ROOT / "data/claims.jsonl").read_text().splitlines()))
    assert len({c["id"] for c in claims}) == len(claims)
    assert Counter(c["label"] for c in claims) == {
        "supported": 10, "contradicted": 11, "no_evidence": 9,
    }
    for c in claims:
        assert c["claim"].strip()
        assert isinstance(c["needs_review"], bool)
        assert bool(c["evidence"]) == (c["label"] != "no_evidence")
        for ev in c["evidence"]:
            assert is_valid_id_format(ev["arxiv_id"])
            assert ev["quote"].strip()


def test_demo_matches_claims_and_csv():
    html = (ROOT / "docs/demo.html").read_text()
    data = html.split('<script id="dataset" type="application/json">', 1)[1]
    demo = json.loads(data.split("</script>", 1)[0])
    claims = map(json.loads, (ROOT / "data/claims.jsonl").read_text().splitlines())
    with (ROOT / "docs/evaluation.csv").open() as file:
        for c, d, row in zip(claims, demo, csv.DictReader(file), strict=True):
            assert c["id"] == d["id"] == row["id"]
            assert c["claim"] == d["claim"]
            assert c["label"] == d["gold"] == row["reference"]
            assert c["evidence"] == d["evidence"]
            for key in ("agents", "baseline"):
                assert d[key] == row[key] and d[key] in LABELS
            assert len(d["verified"]) == d["accepted"] == int(row["agents_verified"])
            assert d["rejected"] == int(row["agents_rejected"]) >= 0
            assert d["total"] == int(row["baseline_proposed"])
            assert d["failed"] == int(row["baseline_failed"])
            assert 0 <= d["failed"] <= d["total"]
            if not d["verified"]:
                assert d["agents"] == "no_evidence"


def test_readme_scores_from_csv():
    with (ROOT / "docs/evaluation.csv").open() as file:
        rows = list(csv.DictReader(file))
    readme = (ROOT / "README.md").read_text()
    for key, name in (("agents", "Agents with arXiv search"),
                      ("baseline", "Single prompt without search")):
        correct = sum(r[key] == r["reference"] for r in rows)
        n = len(rows)
        if key == "agents":
            bad = sum(int(r["agents_rejected"]) for r in rows)
            proposed = bad + sum(int(r["agents_verified"]) for r in rows)
        else:
            bad = sum(int(r["baseline_failed"]) for r in rows)
            proposed = sum(int(r["baseline_proposed"]) for r in rows)
        assert f"| {name} | {correct}/{n} ({correct/n:.1%}) | {proposed} | {bad} |" in readme
