from pydantic import BaseModel, Field
from api.schemas.paper import PaperRead


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    limit: int = Field(default=20, ge=1, le=100)
    year_from: int | None = None
    year_to: int | None = None


class SearchResult(BaseModel):
    paper: PaperRead
    score: float


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult]
    total: int
