"""Heuristic reference list parser — extracts raw citations from paper full text."""
import re
from dataclasses import dataclass


@dataclass
class RawReference:
    raw: str
    doi: str | None = None
    year: int | None = None
    title: str | None = None


def parse_references(full_text: str) -> list[RawReference]:
    ref_section = _extract_reference_section(full_text)
    if not ref_section:
        return []
    return _parse_entries(ref_section)


def _extract_reference_section(text: str) -> str | None:
    match = re.search(
        r"(?:References|REFERENCES|Bibliography|BIBLIOGRAPHY)\s*\n(.+)$",
        text,
        re.DOTALL,
    )
    return match.group(1) if match else None


def _parse_entries(ref_section: str) -> list[RawReference]:
    # Split on numbered entries [1], 1., or hanging-indent paragraphs
    entries = re.split(r"\n(?=\[\d+\]|\d{1,3}\.|\[A-Z])", ref_section)
    results = []
    for entry in entries:
        entry = entry.strip()
        if len(entry) < 20:
            continue
        ref = RawReference(raw=entry)
        doi_match = re.search(r"(10\.\d{4,}/[^\s\"'<>]+)", entry)
        if doi_match:
            ref.doi = doi_match.group(1).rstrip(".,;)")
        year_match = re.search(r"\b(19[89]\d|20[012]\d)\b", entry)
        if year_match:
            ref.year = int(year_match.group(1))
        title_match = re.search(r'"([^"]{10,200})"', entry)
        if title_match:
            ref.title = title_match.group(1)
        results.append(ref)
    return results
