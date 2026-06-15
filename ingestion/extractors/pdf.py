"""PDF text and metadata extraction using PyMuPDF."""
import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class PaperMetadata:
    title: str = ""
    authors: list[str] = field(default_factory=list)
    abstract: str = ""
    year: int | None = None
    doi: str | None = None
    full_text: str = ""


def extract_pdf(path: str | Path) -> PaperMetadata:
    import fitz  # PyMuPDF

    doc = fitz.open(str(path))
    meta = PaperMetadata()

    pdf_meta = doc.metadata or {}
    if pdf_meta.get("title"):
        meta.title = pdf_meta["title"].strip()
    if pdf_meta.get("author"):
        meta.authors = [a.strip() for a in pdf_meta["author"].split(";") if a.strip()]

    pages_text = []
    for page in doc:
        pages_text.append(page.get_text())
    doc.close()

    full_text = "\n".join(pages_text)
    meta.full_text = full_text

    if not meta.title:
        meta.title = _heuristic_title(full_text)

    meta.abstract = _heuristic_abstract(full_text)
    meta.year = _extract_year(full_text)
    meta.doi = _extract_doi(full_text)

    if not meta.authors:
        meta.authors = _heuristic_authors(full_text)

    return meta


def _heuristic_title(text: str) -> str:
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    candidates = [l for l in lines[:20] if 10 < len(l) < 200 and not l.startswith("http")]
    return candidates[0] if candidates else "Untitled"


def _heuristic_abstract(text: str) -> str:
    match = re.search(
        r"(?:Abstract|ABSTRACT)[:\s\n]+(.+?)(?:\n(?:Introduction|INTRODUCTION|Keywords|1\.|Background))",
        text,
        re.DOTALL,
    )
    if match:
        return match.group(1).strip()[:3000]

    paragraphs = [p.strip() for p in re.split(r"\n{2,}", text) if len(p.strip()) > 100]
    return " ".join(paragraphs[:3])[:3000]


def _extract_year(text: str) -> int | None:
    matches = re.findall(r"\b(19[89]\d|20[012]\d)\b", text[:2000])
    if matches:
        return int(matches[0])
    return None


def _extract_doi(text: str) -> str | None:
    match = re.search(r"\b(10\.\d{4,}/[^\s\"'<>]+)", text[:5000])
    return match.group(1).rstrip(".,;)") if match else None


def _heuristic_authors(text: str) -> list[str]:
    match = re.search(
        r"(?:Authors?|By)[:\s]+([A-Z][a-z]+(?: [A-Z][a-z]+)+(?:,\s*[A-Z][a-z]+(?: [A-Z][a-z]+)+)*)",
        text[:3000],
    )
    if match:
        return [a.strip() for a in match.group(1).split(",")]
    return []
