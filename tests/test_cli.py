import pytest

from claim_verifier import cli
from claim_verifier.arxiv_client import Paper


def test_quote_command(monkeypatch, capsys):
    class Local:
        def get(self, arxiv_id):
            return Paper(arxiv_id, "Example", "A small example.")

    monkeypatch.setattr(cli, "ArxivClient", Local)
    monkeypatch.setattr(cli, "version", lambda _: "test")
    assert cli.main(["quote", "2309.11495", "a small example"]) == 0
    assert "quote found" in capsys.readouterr().out
    assert cli.main(["quote", "2309.11495", "missing"]) == 1


def test_quote_invalid_id(monkeypatch):
    monkeypatch.setattr(cli, "version", lambda _: "test")
    with pytest.raises(SystemExit) as exc:
        cli.main(["quote", "invalid", "text"])
    assert exc.value.code == 2
