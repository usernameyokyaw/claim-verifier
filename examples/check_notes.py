"""Check the quotes in reading notes against saved abstracts, fully offline.

A small standalone application that uses claim_verifier as a library.
It supplies its own PaperSource, so no request reaches arXiv or a model.

    python examples/check_notes.py examples/notes.json examples/abstracts.json
"""
import json
import sys
from pathlib import Path

from claim_verifier.arxiv_client import Paper
from claim_verifier.verify import Citation, check_citation


class SavedAbstracts:
    """A PaperSource backed by a JSON file instead of the arXiv API."""

    def __init__(self, path):
        records = json.loads(Path(path).read_text(encoding="utf-8"))
        self._papers = {r["arxiv_id"]: Paper(**r) for r in records}

    def get(self, arxiv_id):
        return self._papers.get(arxiv_id)


def check_notes(notes, source):
    """Return one (note, status) pair per note."""
    results = []
    for note in notes:
        result = check_citation(Citation(note["arxiv_id"], note["quote"]), source)
        if result.ok:
            status = "match"
        elif result.paper_exists:
            status = "quote differs"
        else:
            status = "not in saved abstracts"  # says nothing about arXiv itself
        results.append((note, status))
    return results


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2:
        print("usage: check_notes.py NOTES.json ABSTRACTS.json", file=sys.stderr)
        return 2
    notes = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    results = check_notes(notes, SavedAbstracts(args[1]))
    for note, status in results:
        print(f'{status:24}{note["arxiv_id"]:16}{note["quote"][:60]}')
    return 0 if all(status == "match" for _, status in results) else 1


if __name__ == "__main__":
    sys.exit(main())
