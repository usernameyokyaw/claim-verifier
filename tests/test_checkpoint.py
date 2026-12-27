import json
import sys
from types import SimpleNamespace

import pytest

from scripts import run_eval


def test_resume_after_timeout(tmp_path, monkeypatch):
    data = tmp_path / "data"
    data.mkdir()
    claims = [{"id": str(i), "claim": str(i), "label": "no_evidence"} for i in range(2)]
    (data / "claims.jsonl").write_text("".join(json.dumps(c) + "\n" for c in claims))
    path = tmp_path / "results/trial.jsonl"
    monkeypatch.setattr(sys, "argv", ["run_eval.py", "--checkpoint", str(path)])
    monkeypatch.setattr(run_eval, "ROOT", tmp_path)
    monkeypatch.setattr(run_eval, "get_llm", lambda: SimpleNamespace(model="fixture"))
    monkeypatch.setattr(run_eval, "ArxivClient", object)
    calls = []

    def verify(claim, llm, lib):
        calls.append(claim)
        if len(calls) == 2:
            raise TimeoutError()
        return {"label": "no_evidence", "verified": [], "rejected": []}

    monkeypatch.setattr(run_eval, "verify_claim", verify)
    monkeypatch.setattr(run_eval, "baseline_claim", lambda *_: {"label": "no_evidence", "citations": []})
    with pytest.raises(TimeoutError):
        run_eval.main()
    run_eval.main()
    assert calls == ["0", "1", "1"]
    result = json.loads(next(path.parent.glob("run-*.json")).read_text())
    assert result["summary"]["agents"]["accuracy"] == "2/2"


def test_checkpoint_rejects_changed_inputs(tmp_path):
    path = tmp_path / "trial.jsonl"
    llm = SimpleNamespace(model="fixture")
    claims = [{"id": "1", "claim": "x", "label": "supported"}]
    assert run_eval.load_checkpoint(path, claims, llm) == []
    with pytest.raises(ValueError, match="changed"):
        run_eval.load_checkpoint(path, claims, SimpleNamespace(model="other"))
    with pytest.raises(ValueError, match="changed"):
        run_eval.load_checkpoint(path, [], llm)
