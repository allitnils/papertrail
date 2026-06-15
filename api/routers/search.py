from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.session import get_db
from api.config import get_settings
from api.schemas.search import SearchRequest, SearchResponse, SearchResult
from api.schemas.paper import PaperRead

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=SearchResponse)
async def semantic_search(
    q: str = Query(..., min_length=1),
    limit: int = Query(default=20, ge=1, le=100),
    year_from: int | None = None,
    year_to: int | None = None,
    db: AsyncSession = Depends(get_db),
):
    from ingestion.embedders.sentence_transformer import get_embedder

    embedder = get_embedder()
    query_vector = embedder.encode(q).tolist()

    conditions = ["embedding IS NOT NULL"]
    params: dict = {"embedding": str(query_vector), "limit": limit}

    if year_from:
        conditions.append("year >= :year_from")
        params["year_from"] = year_from
    if year_to:
        conditions.append("year <= :year_to")
        params["year_to"] = year_to

    where_clause = " AND ".join(conditions)

    sql = text(f"""
        SELECT
            id, doi, title, abstract, year, venue, url,
            citation_count, reference_count, created_at,
            1 - (embedding <=> :embedding::vector) AS score
        FROM papers
        WHERE {where_clause}
        ORDER BY embedding <=> :embedding::vector
        LIMIT :limit
    """)

    result = await db.execute(sql, params)
    rows = result.fetchall()

    results = []
    for row in rows:
        paper = PaperRead(
            id=row.id,
            doi=row.doi,
            title=row.title,
            abstract=row.abstract,
            year=row.year,
            venue=row.venue,
            url=row.url,
            citation_count=row.citation_count,
            reference_count=row.reference_count,
            created_at=row.created_at,
            authors=[],
        )
        results.append(SearchResult(paper=paper, score=float(row.score)))

    return SearchResponse(query=q, results=results, total=len(results))
