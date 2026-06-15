"""DOI normalisation and quick metadata from CrossRef."""
import re
from ingestion.extractors.pdf import PaperMetadata
from ingestion.enrichers.crossref import CrossRefClient


def extract_doi_metadata(doi: str) -> PaperMetadata:
    doi = _normalise_doi(doi)
    client = CrossRefClient()
    data = client.fetch(doi)
    if not data:
        return PaperMetadata(doi=doi)

    meta = PaperMetadata()
    meta.doi = doi
    meta.title = _first(data.get("title", [""])) or ""
    meta.year = _extract_year(data)
    meta.authors = _extract_authors(data)
    meta.abstract = _clean_abstract(data.get("abstract", "") or "")
    meta.full_text = ""
    return meta


def _normalise_doi(doi: str) -> str:
    doi = doi.strip()
    match = re.search(r"(10\.\d{4,}/[^\s]+)", doi)
    return match.group(1) if match else doi


def _first(lst: list) -> str | None:
    return lst[0] if lst else None


def _extract_year(data: dict) -> int | None:
    for field in ("published-print", "published-online", "issued"):
        parts = data.get(field, {}).get("date-parts", [[]])
        if parts and parts[0]:
            return int(parts[0][0])
    return None


def _extract_authors(data: dict) -> list[str]:
    authors = []
    for a in data.get("author", []):
        given = a.get("given", "")
        family = a.get("family", "")
        name = f"{given} {family}".strip()
        if name:
            authors.append(name)
    return authors


def _clean_abstract(abstract: str) -> str:
    return re.sub(r"<[^>]+>", "", abstract).strip()
