import asyncio
import logging

from workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="workers.tasks.ingest_pdf_task", max_retries=3)
def ingest_pdf_task(self, pdf_path: str, file_id: str) -> dict:
    try:
        from ingestion.pipeline import ingest_pdf
        paper_id = asyncio.get_event_loop().run_until_complete(ingest_pdf(pdf_path, file_id))
        logger.info("PDF ingested: %s → paper %s", pdf_path, paper_id)
        return {"status": "complete", "paper_id": paper_id}
    except Exception as exc:
        logger.exception("PDF ingestion failed: %s", exc)
        raise self.retry(exc=exc, countdown=30)


@celery_app.task(bind=True, name="workers.tasks.enrich_doi_task", max_retries=3)
def enrich_doi_task(self, doi: str) -> dict:
    try:
        from ingestion.pipeline import ingest_doi
        paper_id = asyncio.get_event_loop().run_until_complete(ingest_doi(doi))
        logger.info("DOI ingested: %s → paper %s", doi, paper_id)
        return {"status": "complete", "paper_id": paper_id}
    except Exception as exc:
        logger.exception("DOI ingestion failed for %s: %s", doi, exc)
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(name="workers.tasks.embed_paper_task")
def embed_paper_task(paper_id: str) -> dict:
    import uuid
    import asyncio
    from api.db.session import AsyncSessionLocal
    from api.models.paper import Paper
    from ingestion.embedders.sentence_transformer import get_embedder

    async def _embed():
        async with AsyncSessionLocal() as db:
            paper = await db.get(Paper, uuid.UUID(paper_id))
            if not paper or not paper.abstract:
                return {"status": "skipped", "reason": "no abstract"}
            embedder = get_embedder()
            vec = embedder.encode(paper.abstract)
            paper.embedding = vec.tolist()
            await db.commit()
            return {"status": "complete", "paper_id": paper_id}

    return asyncio.get_event_loop().run_until_complete(_embed())
