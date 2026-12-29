"""Run the integration example as a separate program and check its verdicts."""
import json
import subprocess
import sys
from pathlib import Path

import httpx
import pytest

from examples.check_notes import SavedAbstracts, check_notes, main

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
NOTES = EXAMPLES / "notes.json"
ABSTRACTS = EXAMPLES / "abstracts.json"


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("the example must stay offline")

    monkeypatch.setattr(httpx.Client, "send", refuse)


def status_of(arxiv_id, quote):
    note = {"arxiv_id": arxiv_id, "quote": quote}
    [(_, status)] = check_notes([note], SavedAbstracts(ABSTRACTS))
    return status


def test_example_runs_as_a_separate_program():
    run = subprocess.run(
        [sys.executable, EXAMPLES / "check_notes.py", NOTES, ABSTRACTS],
        capture_output=True, text=True, timeout=60,
    )
    assert run.returncode == 0, run.stderr
    assert run.stdout.count("match") == len(json.loads(NOTES.read_text())) == 2


def test_punctuation_and_case_are_ignored():
    assert status_of("2309.11495v2", "IN EXPERIMENTS we show CoVe decreases hallucinations!") == "match"


def test_altered_quote_is_reported():
    # "decreases" deliberately changed to "eliminates"
    assert status_of("2309.11495v2", "we show CoVe eliminates hallucinations") == "quote differs"


def test_paper_missing_from_the_file_is_not_called_nonexistent():
    # A real paper that this fixture does not contain
    assert status_of("2303.08896v3", "any text") == "not in saved abstracts"


def test_exit_status_flags_a_bad_note(tmp_path, capsys):
    bad = tmp_path / "notes.json"
    bad.write_text(json.dumps([{"arxiv_id": "2309.11495v2", "quote": "not in the abstract"}]))
    assert main([str(bad), str(ABSTRACTS)]) == 1
    assert "quote differs" in capsys.readouterr().out
    assert main([]) == 2
