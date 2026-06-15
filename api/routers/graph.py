import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.session import get_db
from api.models.citation import Citation
from api.models.paper import Paper
from api.schemas.graph import GraphResponse, GraphNode, GraphEdge, CitationCreate

router = APIRouter(prefix="/graph", tags=["graph"])


@router.get("", response_model=GraphResponse)
async def get_full_graph(db: AsyncSession = Depends(get_db)):
    papers_result = await db.execute(select(Paper))
    papers = papers_result.scalars().all()

    citations_result = await db.execute(select(Citation))
    citations = citations_result.scalars().all()

    from graph.builder import build_graph
    from graph.metrics import compute_metrics
    from graph.layout import compute_layout

    G = build_graph(papers, citations)
    metrics = compute_metrics(G)
    layout = compute_layout(G)

    nodes = []
    for paper in papers:
        pid = str(paper.id)
        m = metrics.get(pid, {})
        pos = layout.get(pid, {"x": 0.0, "y": 0.0})
        nodes.append(GraphNode(
            id=pid,
            doi=paper.doi,
            title=paper.title,
            year=paper.year,
            citation_count=paper.citation_count,
            pagerank=m.get("pagerank", 0.0),
            betweenness=m.get("betweenness", 0.0),
            cluster=m.get("cluster", 0),
            x=pos["x"],
            y=pos["y"],
        ))

    edges = [
        GraphEdge(source=str(c.citing_id), target=str(c.cited_id))
        for c in citations
    ]

    return GraphResponse(
        nodes=nodes,
        edges=edges,
        node_count=len(nodes),
        edge_count=len(edges),
    )


@router.get("/{paper_id}/neighborhood", response_model=GraphResponse)
async def get_neighborhood(
    paper_id: uuid.UUID,
    depth: int = 2,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Paper).where(Paper.id == paper_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Paper not found")

    visited_ids: set[uuid.UUID] = {paper_id}
    frontier = {paper_id}
    for _ in range(depth):
        if not frontier:
            break
        cit_result = await db.execute(
            select(Citation).where(
                Citation.citing_id.in_(frontier) | Citation.cited_id.in_(frontier)
            )
        )
        cits = cit_result.scalars().all()
        new_frontier: set[uuid.UUID] = set()
        for c in cits:
            for nid in (c.citing_id, c.cited_id):
                if nid not in visited_ids:
                    visited_ids.add(nid)
                    new_frontier.add(nid)
        frontier = new_frontier

    papers_result = await db.execute(select(Paper).where(Paper.id.in_(visited_ids)))
    papers = papers_result.scalars().all()
    citations_result = await db.execute(
        select(Citation).where(
            Citation.citing_id.in_(visited_ids) & Citation.cited_id.in_(visited_ids)
        )
    )
    citations = citations_result.scalars().all()

    from graph.builder import build_graph
    from graph.metrics import compute_metrics
    from graph.layout import compute_layout

    G = build_graph(papers, citations)
    metrics = compute_metrics(G)
    layout = compute_layout(G)

    nodes = []
    for paper in papers:
        pid = str(paper.id)
        m = metrics.get(pid, {})
        pos = layout.get(pid, {"x": 0.0, "y": 0.0})
        nodes.append(GraphNode(
            id=pid,
            doi=paper.doi,
            title=paper.title,
            year=paper.year,
            citation_count=paper.citation_count,
            pagerank=m.get("pagerank", 0.0),
            betweenness=m.get("betweenness", 0.0),
            cluster=m.get("cluster", 0),
            x=pos["x"],
            y=pos["y"],
        ))

    edges = [
        GraphEdge(source=str(c.citing_id), target=str(c.cited_id))
        for c in citations
    ]

    return GraphResponse(nodes=nodes, edges=edges, node_count=len(nodes), edge_count=len(edges))


@router.post("/citations", status_code=201)
async def add_citation(payload: CitationCreate, db: AsyncSession = Depends(get_db)):
    from sqlalchemy.dialects.postgresql import insert
    stmt = insert(Citation).values(
        citing_id=payload.citing_id,
        cited_id=payload.cited_id,
    ).on_conflict_do_nothing()
    await db.execute(stmt)
    return {"status": "ok"}
