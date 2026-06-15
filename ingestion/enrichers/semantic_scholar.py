"""Semantic Scholar API client for citation and reference enrichment."""
import logging
import time
import urllib.request
import urllib.parse
import json
from dataclasses import dataclass, field

from api.config import get_settings

logger = logging.getLogger(__name__)

S2_BASE = "https://api.semanticscholar.org/graph/v1/paper"
FIELDS = "title,authors,year,abstract,citationCount,referenceCount,citations,references,externalIds"


@dataclass
class S2Paper:
    paper_id: str = ""
    doi: str | None = None
    title: str = ""
    abstract: str = ""
    year: int | None = None
    authors: list[str] = field(default_factory=list)
    citation_count: int = 0
    reference_count: int = 0
    citations: list[dict] = field(default_factory=list)
    references: list[dict] = field(default_factory=list)


class SemanticScholarClient:
    def __init__(self):
        settings = get_settings()
        self.api_key = settings.SEMANTIC_SCHOLAR_API_KEY
        self._last_call = 0.0
        self._min_interval = 0.34  # ~3 req/s without key; 10/s with key

    def fetch_by_doi(self, doi: str) -> S2Paper | None:
        return self._fetch(f"DOI:{doi}")

    def fetch_by_s2id(self, s2_id: str) -> S2Paper | None:
        return self._fetch(s2_id)

    def _fetch(self, identifier: str) -> S2Paper | None:
        self._throttle()
        encoded = urllib.parse.quote(identifier, safe=":")
        url = f"{S2_BASE}/{encoded}?fields={FIELDS}&limit=50"
        headers = {"User-Agent": "Papertrail/0.1"}
        if self.api_key:
            headers["x-api-key"] = self.api_key
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                if resp.status == 200:
                    return self._parse(json.loads(resp.read().decode()))
        except Exception as exc:
            logger.warning("S2 fetch failed for %s: %s", identifier, exc)
        return None

    def _parse(self, data: dict) -> S2Paper:
        paper = S2Paper()
        paper.paper_id = data.get("paperId", "")
        paper.title = data.get("title", "")
        paper.abstract = data.get("abstract", "") or ""
        paper.year = data.get("year")
        paper.citation_count = data.get("citationCount", 0)
        paper.reference_count = data.get("referenceCount", 0)
        external_ids = data.get("externalIds", {}) or {}
        paper.doi = external_ids.get("DOI")
        paper.authors = [a.get("name", "") for a in data.get("authors", [])]
        paper.citations = [c for c in data.get("citations", []) if c.get("externalIds", {}).get("DOI")]
        paper.references = [r for r in data.get("references", []) if r.get("externalIds", {}).get("DOI")]
        return paper

    def _throttle(self):
        if self.api_key:
            self._min_interval = 0.1
        elapsed = time.monotonic() - self._last_call
        if elapsed < self._min_interval:
            time.sleep(self._min_interval - elapsed)
        self._last_call = time.monotonic()
