# Development dataset

`claims.jsonl` contains 30 claims about reducing hallucinations in language
models. The current split is 10 supported, 11 contradicted and 9 with no
evidence. See the [c28 correction](../docs/decisions.md) for the change
from the original balanced split.

Each line has a unique `id`, the `claim`, a provisional `label`, a list of
`evidence` entries (arXiv ID and verbatim abstract excerpt), and a
`needs_review` flag. All 30 records await independent review.

- **supported** means the cited abstract provides evidence for the claim.
- **contradicted** means the cited abstract provides evidence against it.
- **no_evidence** means the search found insufficient evidence. It does
  not establish that the claim is false or that no relevant paper exists.

Run `python scripts/validate_test_set.py` from the repository root to check
the reference quotes online. A match verifies wording only. Review the
scope, direction and strength of each claim separately.
