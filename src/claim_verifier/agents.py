"""The multi-agent pipeline, wired together with LangGraph.

    claim -> researcher -> checker (code) -> critic --enough--> synthesiser -> result
                 ^                              |
                 +------ not enough (max 3) ----+
"""
from __future__ import annotations

import json
from typing import Protocol, TypedDict

from langgraph.graph import END, StateGraph

from .arxiv_client import Paper
from .llm import LLM, parse_json
from .verify import Citation, check_citation

MAX_ROUNDS = 3
LABELS = ("supported", "contradicted", "no_evidence")


class Library(Protocol):
    def get(self, arxiv_id: str) -> Paper | None: ...
    def search(self, query: str, max_results: int = 5) -> list[Paper]: ...


class State(TypedDict, total=False):
    claim: str
    round: int
    feedback: str
    candidates: list[dict]      # what the researcher proposed
    verified: list[dict]        # what survived the code checker
    rejected: list[dict]        # what the checker threw out, with the reason
    enough: bool
    label: str
    reasoning: str
    trace: list[str]            # human-readable log of every step (for the demo)


RESEARCHER_QUERY = """You search arXiv for evidence about a research claim.
Reply with JSON only: {"query": "<3-8 keyword arXiv search query>"}"""

RESEARCHER_PICK = """You are a careful research assistant. You get a claim and some arXiv
abstracts. Pick sentences that SUPPORT or CONTRADICT the claim.
Rules: copy each quote word for word from an abstract below; never invent ids or text.
Reply with JSON only: {"citations": [{"arxiv_id": "...", "quote": "...", "stance": "supports|contradicts"}]}
Return an empty list if nothing is relevant."""

CRITIC = """You are a strict critic. Decide if the verified evidence is enough to
label the claim as supported or contradicted. If evidence clearly is absent after
searching, that is also enough (the label will be no_evidence).
Reply with JSON only: {"enough": true|false, "feedback": "<what to search for next, if not enough>"}"""

SYNTHESISER = """You write the final verdict on a research claim using ONLY the
verified evidence given. Labels: supported, contradicted, no_evidence.
Reply with JSON only: {"label": "...", "reasoning": "<2-3 sentences citing arXiv ids>"}"""


def build_graph(llm: LLM, library: Library, max_results: int = 5):
    def researcher(state: State) -> State:
        rnd = state.get("round", 0) + 1
        hint = f"\nCritic feedback from last round: {state['feedback']}" if state.get("feedback") else ""
        query = parse_json(llm.ask(RESEARCHER_QUERY, f"Claim: {state['claim']}{hint}"))["query"]
        papers = library.search(query, max_results=max_results)
        abstracts = "\n\n".join(f"[{p.arxiv_id}] {p.title}\n{p.abstract}" for p in papers)
        picked = parse_json(llm.ask(RESEARCHER_PICK, f"Claim: {state['claim']}\n\nAbstracts:\n{abstracts}"))
        cands = picked.get("citations", []) if isinstance(picked, dict) else []
        trace = state.get("trace", []) + [f"round {rnd}: researcher searched '{query}', found {len(papers)} papers, proposed {len(cands)} quotes"]
        return {"round": rnd, "candidates": cands, "trace": trace}

    def checker(state: State) -> State:
        verified = list(state.get("verified", []))
        rejected = list(state.get("rejected", []))
        for c in state.get("candidates", []):
            res = check_citation(Citation(str(c.get("arxiv_id", "")), str(c.get("quote", ""))), library)
            (verified if res.ok else rejected).append({**c, "check": res.reason})
        trace = state["trace"] + [f"checker (code): kept {len(verified)} total, rejected {len(rejected)} total"]
        return {"verified": verified, "rejected": rejected, "trace": trace}

    def critic(state: State) -> State:
        if state["round"] >= MAX_ROUNDS:
            return {"enough": True, "trace": state["trace"] + ["critic: round limit reached, stopping"]}
        out = parse_json(llm.ask(CRITIC, f"Claim: {state['claim']}\nVerified evidence:\n{json.dumps(state['verified'], indent=1)}"))
        enough = bool(out.get("enough"))
        trace = state["trace"] + [f"critic: {'enough' if enough else 'not enough -> ' + out.get('feedback', '')}"]
        return {"enough": enough, "feedback": out.get("feedback", ""), "trace": trace}

    def synthesiser(state: State) -> State:
        out = parse_json(llm.ask(SYNTHESISER, f"Claim: {state['claim']}\nVerified evidence:\n{json.dumps(state['verified'], indent=1)}"))
        label = out.get("label", "no_evidence")
        if label not in LABELS:
            label = "no_evidence"
        if not state["verified"]:
            label = "no_evidence"  # never claim support/contradiction without checked evidence
        return {"label": label, "reasoning": out.get("reasoning", ""), "trace": state["trace"] + [f"synthesiser: {label}"]}

    g = StateGraph(State)
    g.add_node("researcher", researcher)
    g.add_node("checker", checker)
    g.add_node("critic", critic)
    g.add_node("synthesiser", synthesiser)
    g.set_entry_point("researcher")
    g.add_edge("researcher", "checker")
    g.add_edge("checker", "critic")
    g.add_conditional_edges("critic", lambda s: "synthesiser" if s["enough"] else "researcher")
    g.add_edge("synthesiser", END)
    return g.compile()


def verify_claim(claim: str, llm: LLM, library: Library) -> State:
    return build_graph(llm, library).invoke({"claim": claim, "trace": []})
