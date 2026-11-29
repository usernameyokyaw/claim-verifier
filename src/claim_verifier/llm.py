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


class ClaudeCodeLLM:
    """Runs the model through the local Claude Code CLI (`claude -p`).

    Uses the Claude subscription the computer is logged in with, so no API key
    or extra cost for local runs. Slower than the API. Not usable on a hosted
    demo, where nobody is logged in.
    """

    def __init__(self, model: str | None = None, timeout: int = 300):
        self.model = model or os.environ.get("CLAIM_VERIFIER_MODEL", "sonnet")
        self.timeout = timeout

    def ask(self, system: str, user: str) -> str:
        import subprocess

        # No tools, no MCP servers, and don't save each call as a Claude Code session
        cmd = [
            "claude", "-p", "--model", self.model, "--system-prompt", system,
            "--max-turns", "1", "--tools", "", "--strict-mcp-config", "--no-session-persistence",
        ]
        # A single call sometimes fails for a moment (network, busy server).
        # Try up to 3 times, waiting longer each time, before giving up.
        import time

        for attempt in range(3):
            out = subprocess.run(cmd, input=user, capture_output=True, text=True, timeout=self.timeout)
            if out.returncode == 0:
                return out.stdout
            if attempt < 2:
                time.sleep(15 * (attempt + 1))
        detail = (out.stderr.strip() or out.stdout.strip())[:500]
        raise RuntimeError(f"claude -p failed (exit {out.returncode}) after 3 tries: {detail}")


def get_llm() -> LLM:
    """Pick the backend: CLAIM_VERIFIER_BACKEND=api|claude-code.

    Default: the API when ANTHROPIC_API_KEY is set, otherwise Claude Code.
    """
    backend = os.environ.get("CLAIM_VERIFIER_BACKEND")
    if backend is None:
        backend = "api" if os.environ.get("ANTHROPIC_API_KEY") else "claude-code"
    return AnthropicLLM() if backend == "api" else ClaudeCodeLLM()
