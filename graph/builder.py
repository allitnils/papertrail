"""Build a NetworkX directed graph from paper and citation ORM objects."""
from __future__ import annotations
import networkx as nx


def build_graph(papers, citations) -> nx.DiGraph:
    G = nx.DiGraph()
    for paper in papers:
        G.add_node(
            str(paper.id),
            doi=paper.doi or "",
            title=paper.title,
            year=paper.year or 0,
            citation_count=paper.citation_count,
        )
    for citation in citations:
        src = str(citation.citing_id)
        dst = str(citation.cited_id)
        if G.has_node(src) and G.has_node(dst):
            G.add_edge(src, dst)
    return G
