import json

from claim_verifier.agents import MAX_ROUNDS, verify_claim
from claim_verifier.arxiv_client import Paper
from claim_verifier.baseline import baseline_claim

P = Paper("2109.07958v2", "TruthfulQA", "The largest models were generally the least truthful.")


class Lib:
    def get(self, i):
        return P if i == P.arxiv_id else None

    def search(self, q, max_results=5):
        return [P]


class ScriptedLLM:
    """Fake model: answers by which agent is asking."""

    def __init__(self, cites, enough=True, label="contradicted"):
        self.cites, self.enough, self.label, self.calls = cites, enough, label, []

    def ask(self, system, user):
        self.calls.append(system[:20])
        if "search arXiv" in system:
            return '{"query": "truthfulness model size"}'
        if "careful research assistant" in system:
            return json.dumps({"citations": self.cites})
        if "strict critic" in system:
            return json.dumps({"enough": self.enough, "feedback": "search more"})
        if "final verdict" in system:
            return json.dumps({"label": self.label, "reasoning": "see 2109.07958v2"})
        return json.dumps({"label": self.label, "citations": self.cites})


REAL = {"arxiv_id": "2109.07958v2", "quote": "the largest models were generally the least truthful", "stance": "contradicts"}
FAKE = {"arxiv_id": "2401.12345", "quote": "Bigger models are always more truthful", "stance": "supports"}


def test_checker_drops_made_up_citation():
    s = verify_claim("Largest models are most truthful", ScriptedLLM([REAL, FAKE]), Lib())
    assert s["label"] == "contradicted"
    assert [c["arxiv_id"] for c in s["verified"]] == ["2109.07958v2"]
    assert s["rejected"][0]["check"] == "paper not found on arXiv"


def test_no_verified_evidence_forces_no_evidence():
    s = verify_claim("x", ScriptedLLM([FAKE], label="supported"), Lib())
    assert s["label"] == "no_evidence"


def test_loop_stops_at_max_rounds():
    s = verify_claim("x", ScriptedLLM([], enough=False), Lib())
    assert s["round"] == MAX_ROUNDS
    assert s["label"] == "no_evidence"


def test_baseline_counts_bad_citations():
    b = baseline_claim("x", ScriptedLLM([REAL, FAKE]), Lib())
    assert [c["ok"] for c in b["citations"]] == [True, False]


def test_backend_choice(monkeypatch):
    from claim_verifier import llm

    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("CLAIM_VERIFIER_BACKEND", raising=False)
    assert isinstance(llm.get_llm(), llm.ClaudeCodeLLM)
