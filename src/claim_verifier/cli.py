"""Check an arXiv quotation without a model, or run the optional agents."""
import argparse
from importlib.metadata import version

import httpx

from .arxiv_client import ArxivClient, is_valid_id_format
from .verify import Citation, check_citation


def main(argv=None):
    parser = argparse.ArgumentParser(prog="arxiv-claim-verifier")
    parser.add_argument("--version", action="version", version=version("arxiv-claim-verifier"))
    commands = parser.add_subparsers(dest="command", required=True)
    quote = commands.add_parser("quote", help="Match a quote against an arXiv abstract")
    quote.add_argument("arxiv_id")
    quote.add_argument("text")
    claim = commands.add_parser("claim", help="Search arXiv using the optional model backend")
    claim.add_argument("text")
    args = parser.parse_args(argv)
    if not args.text.strip():
        parser.error("Provide non-empty text")
    try:
        if args.command == "quote":
            if not is_valid_id_format(args.arxiv_id):
                parser.error("Invalid arXiv identifier")
            result = check_citation(Citation(args.arxiv_id, args.text), ArxivClient())
            print(result.reason)
            return 0 if result.ok else 1

        try:
            from .agents import verify_claim
            from .llm import get_llm
        except ImportError:
            parser.error("Install arxiv-claim-verifier[agents] to use the claim command")
        state = verify_claim(args.text, get_llm(), ArxivClient())
        print(state["label"], state["reasoning"], sep="\n")
        for item in state["verified"]:
            print(f'[{item["arxiv_id"]}] {item["quote"]}')
        return 0
    except httpx.HTTPError:
        parser.error("Network request failed. Check connectivity and try again.")
