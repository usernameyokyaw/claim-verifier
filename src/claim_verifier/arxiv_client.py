"""Small arXiv API client. Plain HTTP, no LLM involved."""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass

import httpx

API_URL = "https://export.arxiv.org/api/query"
_NS = {"a": "http://www.w3.org/2005/Atom"}
_ID_RE = re.compile(r"^(\d{4}\.\d{4,5}|[a-z\-]+(\.[A-Z]{2})?/\d{7})(v\d+)?$")


@dataclass(frozen=True)
class Paper:
    arxiv_id: str
    title: str
    abstract: str


def is_valid_id_format(arxiv_id: str) -> bool:
    return bool(_ID_RE.match(arxiv_id.strip()))


def _parse(xml_text: str) -> list[Paper]:
    root = ET.fromstring(xml_text)
    papers = []
    for entry in root.findall("a:entry", _NS):
        raw_id = entry.findtext("a:id", default="", namespaces=_NS)
        title = entry.findtext("a:title", default="", namespaces=_NS)
        summary = entry.findtext("a:summary", default="", namespaces=_NS)
        # arXiv returns an error entry (no title) for unknown ids
        if not title.strip() or "/abs/" not in raw_id:
            continue
        arxiv_id = raw_id.split("/abs/", 1)[1]
        papers.append(Paper(arxiv_id, " ".join(title.split()), " ".join(summary.split())))
    return papers


class ArxivClient:
    def __init__(self, timeout: float = 30.0):
        self._http = httpx.Client(timeout=timeout)

    def get(self, arxiv_id: str) -> Paper | None:
        """Return the paper, or None if the id does not exist."""
        if not is_valid_id_format(arxiv_id):
            return None
        r = self._http.get(API_URL, params={"id_list": arxiv_id})
        r.raise_for_status()
        papers = _parse(r.text)
        return papers[0] if papers else None

    def search(self, query: str, max_results: int = 5) -> list[Paper]:
        r = self._http.get(
            API_URL, params={"search_query": f"all:{query}", "max_results": max_results}
        )
        r.raise_for_status()
        return _parse(r.text)
