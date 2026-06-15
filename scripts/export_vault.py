#!/usr/bin/env python3
"""
Export all papers in the library to an Obsidian-compatible markdown vault.

Usage:
    python scripts/export_vault.py --output ~/vault/Literature
"""
import argparse
import asyncio
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def slugify(title: str) -> str:
    slug = re.sub(r"[^\w\s-]", "", title.lower())
    return re.sub(r"[\s_-]+", "-", slug).strip("-")[:80]


async def export_vault(output_dir: str):
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload
    from api.db.session import AsyncSessionLocal
    from api.models.paper import Paper
    from api.models.author import PaperAuthor

    os.makedirs(output_dir, exist_ok=True)

    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Paper).options(selectinload(Paper.paper_authors).selectinload(PaperAuthor.author))
        )
        papers = result.scalars().all()

    print(f"Exporting {len(papers)} papers to {output_dir}/")
    exported = 0

    for paper in papers:
        authors = ", ".join(
            pa.author.name for pa in sorted(paper.paper_authors, key=lambda x: x.position)
        )
        filename = f"{paper.year or 'unknown'}-{slugify(paper.title)}.md"
        filepath = os.path.join(output_dir, filename)

        lines = [
            "---",
            f'title: "{paper.title}"',
            f'authors: "{authors}"',
            f"year: {paper.year or ''}",
            f'doi: "{paper.doi or ""}"',
            f'venue: "{paper.venue or ""}"',
            f"citation_count: {paper.citation_count}",
            "tags: [literature, paper]",
            "---",
            "",
            f"# {paper.title}",
            "",
            f"**Authors:** {authors or 'Unknown'}",
            f"**Year:** {paper.year or 'Unknown'}",
            f"**DOI:** [{paper.doi}](https://doi.org/{paper.doi})" if paper.doi else "**DOI:** N/A",
            f"**Venue:** {paper.venue or 'N/A'}",
            f"**Citations:** {paper.citation_count}",
            "",
            "## Abstract",
            "",
            paper.abstract or "_No abstract available._",
            "",
            "## Notes",
            "",
            "",
            "## Key Points",
            "",
            "- ",
            "",
            "## Connections",
            "",
            "- ",
        ]

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        exported += 1

    print(f"✓ Exported {exported} notes to {output_dir}/")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export Papertrail library to Obsidian vault")
    parser.add_argument("--output", default="./vault-export", help="Output directory")
    args = parser.parse_args()
    asyncio.run(export_vault(args.output))
