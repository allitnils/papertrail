"""Full ingestion pipeline: PDF/DOI → DB record with metadata, authors, embeddings, and citations."""
import asyncio
import logging
import uuid
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.session import AsyncSessionLocal
from api.models.paper import Paper
from api.models.author import Author, PaperAuthor
from api.models.citation import Citation
from ingestion.extractors.pdf import extract_pdf, PaperMetadata
from ingestion.extractors.doi import extract_doi_metadata
from ingestion.enrichers.crossref import CrossRefClient
from ingestion.enrichers.semantic_scholar import SemanticScholarClient
from ingestion.enrichers.orcid import lookup_orcid_by_name
from ingestion.embedders.sentence_transformer import get_embedder

logger = logging.getLogger(__name__)


async def ingest_pdf(pdf_path: str, file_id: str) -> str:
    """Ingest a PDF file. Returns the created paper UUID."""
    meta = extract_pdf(pdf_path)
    if meta.doi:
        try:
            doi_meta = extract_doi_metadata(meta.doi)
            if doi_meta.title:
                meta.title = doi_meta.title
            if doi_meta.authors:
                meta.authors = doi_meta.authors
            if doi_meta.abstract and not meta.abstract:
                meta.abstract = doi_meta.abstract
            if doi_meta.year:
                meta.year = doi_meta.year
        except Exception as exc:
            logger.warning("DOI enrichment failed for %s: %s", meta.doi, exc)

    async with AsyncSessionLocal() as db:
        paper_id = await _upsert_paper(db, meta, pdf_path=pdf_path)
        await db.commit()

    await _enrich_and_embed(str(paper_id), meta.doi)
    return str(paper_id)


async def ingest_doi(doi: str) -> str:
    """Ingest a paper by DOI. Returns the created/found paper UUID."""
    meta = extract_doi_metadata(doi)
    async with AsyncSessionLocal() as db:
        paper_id = await _upsert_paper(db, meta)
        await db.commit()

    await _enrich_and_embed(str(paper_id), doi)
    return str(paper_id)


async def _upsert_paper(db: AsyncSession, meta: PaperMetadata, pdf_path: str | None = None) -> uuid.UUID:
    if meta.doi:
        result = await db.execute(select(Paper).where(Paper.doi == meta.doi))
        existing = result.scalar_one_or_none()
        if existing:
            return existing.id

    paper = Paper(
        doi=meta.doi,
        title=meta.title or "Untitled",
        abstract=meta.abstract or None,
        year=meta.year,
        pdf_path=pdf_path,
    )
    db.add(paper)
    await db.flush()

    for i, name in enumerate(meta.authors):
        author = await _get_or_create_author(db, name)
        db.add(PaperAuthor(paper_id=paper.id, author_id=author.id, position=i))

    await db.flush()
    return paper.id


async def _get_or_create_author(db: AsyncSession, name: str) -> Author:
    result = await db.execute(select(Author).where(Author.name == name))
    existing = result.scalar_one_or_none()
    if existing:
        return existing
    author = Author(name=name)
    db.add(author)
    await db.flush()
    return author


async def _enrich_and_embed(paper_id: str, doi: str | None):
    async with AsyncSessionLocal() as db:
        paper = await db.get(Paper, uuid.UUID(paper_id))
        if not paper:
            return

        if doi:
            s2_client = SemanticScholarClient()
            s2 = s2_client.fetch_by_doi(doi)
            if s2:
                paper.citation_count = s2.citation_count
                paper.reference_count = s2.reference_count
                if not paper.abstract and s2.abstract:
                    paper.abstract = s2.abstract

                for ref in s2.references[:50]:
                    ref_doi = ref.get("externalIds", {}).get("DOI")
                    if ref_doi:
                        ref_result = await db.execute(select(Paper).where(Paper.doi == ref_doi))
                        ref_paper = ref_result.scalar_one_or_none()
                        if ref_paper:
                            from sqlalchemy.dialects.postgresql import insert
                            stmt = insert(Citation).values(
                                citing_id=paper.id, cited_id=ref_paper.id
                            ).on_conflict_do_nothing()
                            await db.execute(stmt)

        if paper.abstract:
            embedder = get_embedder()
            vec = embedder.encode(paper.abstract)
            paper.embedding = vec.tolist()

        await db.commit()
