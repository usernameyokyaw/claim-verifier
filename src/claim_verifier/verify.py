"""Deterministic citation checks.

This is the part of the system that is NOT an LLM. Every citation an agent
produces must pass these checks before the critic agent ever sees it, so a
made-up paper or a made-up quote is caught by code, not by another model.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Protocol

from .arxiv_client import Paper


class PaperSource(Protocol):
    def get(self, arxiv_id: str) -> Paper | None: ...


@dataclass(frozen=True)
class Citation:
    arxiv_id: str
    quote: str  # sentence the agent claims appears in the paper's abstract


@dataclass(frozen=True)
class CheckResult:
    citation: Citation
    paper_exists: bool
    quote_found: bool
    reason: str

    @property
    def ok(self) -> bool:
        return self.paper_exists and self.quote_found


# A token is a word or a number. Numbers keep their sign, decimal point and
# thousands separator, so "5" is not found inside "1.5", "-5" or "10,005".
_TOKEN_RE = re.compile(r"(?:(?<![\w\-])(?<!\w\$)-(?=\d))?\w+(?:(?<=\d)[.,](?=\d)\w+)*")


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower()
    text = text.replace("{,}", ",")  # LaTeX thousands separator
    text = re.sub("[\u2212\u2013]", "-", text)  # minus sign and en dash
    text = re.sub(r"(?<![\w\-])(?<!\w\$)-\$(?=[\d.])", "-", text)  # -$5 and $-$5
    text = re.sub(r"(?<![\w.])\.(?=\d)", "0.", text)  # .5 is 0.5
    return " ".join(_TOKEN_RE.findall(text))


def contains_quote(text: str, quote: str) -> bool:
    """True if the quote's whole words appear in order, without gaps."""
    return f" {normalize(quote)} " in f" {normalize(text)} "


def check_citation(citation: Citation, source: PaperSource) -> CheckResult:
    paper = source.get(citation.arxiv_id)
    if paper is None:
        return CheckResult(citation, False, False, "paper not found on arXiv")
    if not normalize(citation.quote):
        return CheckResult(citation, True, False, "empty quote")
    if contains_quote(paper.abstract, citation.quote):
        return CheckResult(citation, True, True, "quote found in abstract")
    return CheckResult(citation, True, False, "quote not in abstract")


def check_all(citations: list[Citation], source: PaperSource) -> list[CheckResult]:
    return [check_citation(c, source) for c in citations]
