# claim-verifier

A multi-agent system that checks research claims against **real** arXiv papers
and labels each claim **supported / contradicted / no evidence**, showing the
exact sentence from the paper behind every decision.

> Status: early development. Target: working demo and evaluation by end of January 2027.

## Why

Ask a single LLM "is this claim true? cite a source" and it will often invent a
paper, or quote a sentence the paper never says. This project tests whether
splitting the job across specialised agents, with a deterministic (non-LLM)
citation checker in the loop, reduces made-up citations and improves accuracy.

## Architecture

```
Claim ──► Researcher agent ──► Citation checker ──► Critic agent ──► Synthesiser agent ──► Report
              ▲               (plain Python,          │
              │                not an LLM)            │ evidence insufficient
              └──────────────── retry (max 3) ◄───────┘
```

- **Researcher agent** searches arXiv and proposes evidence (paper id + quote).
- **Citation checker** (`src/claim_verifier/verify.py`) confirms the paper exists
  and that the quoted sentence really appears in its abstract. Made-up citations
  are dropped here, by code.
- **Critic agent** decides whether the verified evidence is enough; if not, it
  sends the researcher back with feedback (at most 3 rounds).
- **Synthesiser agent** writes the final label and reasoning.

Built with LangGraph. All agents use the same model so the comparison with a
single-prompt baseline is fair.

## Evaluation

30 hand-labelled claims (`data/`), scored on label accuracy and made-up citation
rate, against a single-LLM baseline. Results will be published here.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,agents]"
pytest

# Model backend: with ANTHROPIC_API_KEY set it uses the API; otherwise it runs
# through the local Claude Code CLI (`claude -p`) and your Claude subscription.
python scripts/check_claim.py "The largest language models are the most truthful."
python scripts/run_eval.py --limit 3   # full run: drop --limit
```

## How this was built

This project is developed with AI coding agents under my direction: I design the
architecture, write the test labels, and review every change; the agents write
most of the code. A short log of key decisions and failures will be kept in
`docs/`.
