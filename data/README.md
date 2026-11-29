# Test set

`claims.jsonl` will hold 30 hand-labelled claims (10 supported, 10 contradicted,
10 no evidence) on one narrow topic. One JSON object per line:

```json
{"id": "c01", "claim": "...", "label": "supported|contradicted|no_evidence", "evidence": [{"arxiv_id": "...", "quote": "..."}]}
```

Every `evidence` entry must pass `claim_verifier.verify.check_citation` before
it goes into the file, so the test set itself contains no made-up citations.
