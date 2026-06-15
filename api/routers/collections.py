import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.db.session import get_db
from api.models.collection import Collection, PaperCollection
from api.models.paper import Paper

router = APIRouter(prefix="/collections", tags=["collections"])


class CollectionCreate(BaseModel):
    name: str
    color: str = "#6366f1"
    description: str | None = None


class CollectionRead(BaseModel):
    id: uuid.UUID
    name: str
    color: str
    description: str | None
    paper_count: int = 0

    model_config = {"from_attributes": True}


@router.get("", response_model=list[CollectionRead])
async def list_collections(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Collection).options(selectinload(Collection.paper_collections))
    )
    collections = result.scalars().all()
    return [
        CollectionRead(
            id=c.id,
            name=c.name,
            color=c.color,
            description=c.description,
            paper_count=len(c.paper_collections),
        )
        for c in collections
    ]


@router.post("", response_model=CollectionRead, status_code=status.HTTP_201_CREATED)
async def create_collection(payload: CollectionCreate, db: AsyncSession = Depends(get_db)):
    col = Collection(**payload.model_dump())
    db.add(col)
    await db.flush()
    await db.refresh(col)
    return CollectionRead(id=col.id, name=col.name, color=col.color, description=col.description)


@router.post("/{collection_id}/papers/{paper_id}", status_code=status.HTTP_201_CREATED)
async def add_paper_to_collection(
    collection_id: uuid.UUID,
    paper_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    col = await db.get(Collection, collection_id)
    if not col:
        raise HTTPException(status_code=404, detail="Collection not found")
    paper = await db.get(Paper, paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    existing = await db.execute(
        select(PaperCollection).where(
            PaperCollection.paper_id == paper_id,
            PaperCollection.collection_id == collection_id,
        )
    )
    if not existing.scalar_one_or_none():
        db.add(PaperCollection(paper_id=paper_id, collection_id=collection_id))

    return {"status": "ok"}


@router.delete("/{collection_id}/papers/{paper_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_paper_from_collection(
    collection_id: uuid.UUID,
    paper_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(PaperCollection).where(
            PaperCollection.paper_id == paper_id,
            PaperCollection.collection_id == collection_id,
        )
    )
    pc = result.scalar_one_or_none()
    if pc:
        await db.delete(pc)


@router.delete("/{collection_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_collection(collection_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    col = await db.get(Collection, collection_id)
    if not col:
        raise HTTPException(status_code=404, detail="Collection not found")
    await db.delete(col)
