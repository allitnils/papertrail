import uuid
from pydantic import BaseModel


class GraphNode(BaseModel):
    id: str
    doi: str | None
    title: str
    year: int | None
    citation_count: int
    pagerank: float = 0.0
    betweenness: float = 0.0
    cluster: int = 0
    x: float = 0.0
    y: float = 0.0


class GraphEdge(BaseModel):
    source: str
    target: str


class GraphResponse(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    node_count: int
    edge_count: int


class CitationCreate(BaseModel):
    citing_id: uuid.UUID
    cited_id: uuid.UUID
