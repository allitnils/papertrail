import os
import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.config import get_settings
from api.db.session import get_db
from api.models.paper import Paper
from api.models.author import Author, PaperAuthor
from api.schemas.paper import PaperCreate, PaperRead, PaperList, PaperUpdate, DOIImportRequest
from workers.tasks import ingest_pdf_task, enrich_doi_task

router = APIRouter(prefix="/papers", tags=["papers"])


def _paper_with_authors_query():
    return select(Paper).options(selectinload(Paper.paper_authors).selectinload(PaperAuthor.author))


@router.get("", response_model=PaperList)
async def list_papers(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    q: str | None = Query(default=None),
    year: int | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    offset = (page - 1) * size
    stmt = _paper_with_authors_query()
    count_stmt = select(func.count()).select_from(Paper)

    if q:
        stmt = stmt.where(Paper.title.ilike(f"%{q}%"))
        count_stmt = count_stmt.where(Paper.title.ilike(f"%{q}%"))
    if year:
        stmt = stmt.where(Paper.year == year)
        count_stmt = count_stmt.where(Paper.year == year)

    stmt = stmt.order_by(Paper.created_at.desc()).offset(offset).limit(size)

    result = await db.execute(stmt)
    papers = result.scalars().all()
    total_result = await db.execute(count_stmt)
    total = total_result.scalar_one()

    return PaperList(
        items=[_paper_to_read(p) for p in papers],
        total=total,
        page=page,
        size=size,
    )


@router.post("", response_model=PaperRead, status_code=status.HTTP_201_CREATED)
async def create_paper(payload: PaperCreate, db: AsyncSession = Depends(get_db)):
    paper = Paper(**payload.model_dump())
    db.add(paper)
    await db.flush()
    await db.refresh(paper)
    return _paper_to_read(paper)


@router.post("/upload", response_model=dict)
async def upload_pdf(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    settings = get_settings()
    if not file.filename or not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    file_id = str(uuid.uuid4())
    dest = upload_dir / f"{file_id}.pdf"

    size = 0
    with open(dest, "wb") as f:
        for chunk in iter(lambda: file.file.read(1024 * 1024), b""):
            size += len(chunk)
            if size > settings.MAX_UPLOAD_MB * 1024 * 1024:
                os.remove(dest)
                raise HTTPException(status_code=413, detail=f"File exceeds {settings.MAX_UPLOAD_MB}MB limit")
            f.write(chunk)

    task = ingest_pdf_task.delay(str(dest), file_id)
    return {"task_id": task.id, "file_id": file_id, "status": "queued"}


@router.post("/import-doi", response_model=dict, status_code=status.HTTP_202_ACCEPTED)
async def import_doi(payload: DOIImportRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(Paper).where(Paper.doi == payload.doi))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Paper with this DOI already exists")
    task = enrich_doi_task.delay(payload.doi)
    return {"task_id": task.id, "doi": payload.doi, "status": "queued"}


@router.get("/{paper_id}", response_model=PaperRead)
async def get_paper(paper_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        _paper_with_authors_query().where(Paper.id == paper_id)
    )
    paper = result.scalar_one_or_none()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    return _paper_to_read(paper)


@router.patch("/{paper_id}", response_model=PaperRead)
async def update_paper(paper_id: uuid.UUID, payload: PaperUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(_paper_with_authors_query().where(Paper.id == paper_id))
    paper = result.scalar_one_or_none()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(paper, field, value)
    await db.flush()
    await db.refresh(paper)
    return _paper_to_read(paper)


@router.delete("/{paper_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_paper(paper_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Paper).where(Paper.id == paper_id))
    paper = result.scalar_one_or_none()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    await db.delete(paper)


def _paper_to_read(paper: Paper) -> PaperRead:
    from api.schemas.author import AuthorRead
    authors = []
    if paper.paper_authors:
        for pa in sorted(paper.paper_authors, key=lambda x: x.position):
            authors.append(AuthorRead.model_validate(pa.author))
    return PaperRead(
        id=paper.id,
        title=paper.title,
        abstract=paper.abstract,
        year=paper.year,
        venue=paper.venue,
        url=paper.url,
        doi=paper.doi,
        citation_count=paper.citation_count,
        reference_count=paper.reference_count,
        created_at=paper.created_at,
        authors=authors,
    )
