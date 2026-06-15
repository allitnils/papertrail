import uuid
from datetime import datetime
from pydantic import BaseModel, Field
from api.schemas.author import AuthorRead


class PaperBase(BaseModel):
    title: str
    abstract: str | None = None
    year: int | None = None
    venue: str | None = None
    url: str | None = None
    doi: str | None = None


class PaperCreate(PaperBase):
    pass


class PaperUpdate(BaseModel):
    title: str | None = None
    abstract: str | None = None
    year: int | None = None
    venue: str | None = None
    url: str | None = None


class PaperRead(PaperBase):
    id: uuid.UUID
    citation_count: int
    reference_count: int
    created_at: datetime
    authors: list[AuthorRead] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class PaperList(BaseModel):
    items: list[PaperRead]
    total: int
    page: int
    size: int


class DOIImportRequest(BaseModel):
    doi: str
