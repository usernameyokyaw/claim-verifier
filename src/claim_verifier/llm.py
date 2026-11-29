"""One tiny interface for talking to a language model.

Every agent goes through `LLM.ask`, so tests can swap in a fake model and the
real model can be changed in one place (env var CLAIM_VERIFIER_MODEL).
"""
from __future__ import annotations

import json
import os
import re
from typing import Protocol

DEFAULT_MODEL = os.environ.get("CLAIM_VERIFIER_MODEL", "claude-sonnet-5-5")


class LLM(Protocol):
    def ask(self, system: str, user: str) -> str: ...


def parse_json(text: str):
    """Pull the first JSON object or array out of a model reply."""
    match = re.search(r"(\{.*\}|\[.*\])", text, re.DOTALL)
    if not match:
        raise ValueError(f"no JSON in model reply: {text[:200]!r}")
    return json.loads(match.group(1))


class AnthropicLLM:
    """Real model. Needs ANTHROPIC_API_KEY in the environment."""

    def __init__(self, model: str = DEFAULT_MODEL, max_tokens: int = 1500):
        import anthropic

        self._client = anthropic.Anthropic()
        self.model = model
        self.max_tokens = max_tokens

    def ask(self, system: str, user: str) -> str:
        msg = self._client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=0,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return "".join(b.text for b in msg.content if b.type == "text")
