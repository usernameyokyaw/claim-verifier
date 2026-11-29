"""Try one claim and watch the agents work.

Usage:  ANTHROPIC_API_KEY=... python scripts/check_claim.py "Your claim here"
"""
import sys

from claim_verifier.agents import verify_claim
from claim_verifier.arxiv_client import ArxivClient
from claim_verifier.llm import get_llm

state = verify_claim(" ".join(sys.argv[1:]), get_llm(), ArxivClient())
for line in state["trace"]:
    print("-", line)
print(f"\nLABEL: {state['label']}\n{state['reasoning']}")
for c in state["verified"]:
    print(f'  [{c["arxiv_id"]}] "{c["quote"]}"')
