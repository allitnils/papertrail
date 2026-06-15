"""Export citation graph to GraphML and GEXF formats."""
from __future__ import annotations
import io
import networkx as nx


def export_graphml(G: nx.DiGraph) -> str:
    buf = io.BytesIO()
    nx.write_graphml(G, buf)
    return buf.getvalue().decode("utf-8")


def export_gexf(G: nx.DiGraph) -> str:
    buf = io.BytesIO()
    nx.write_gexf(G, buf)
    return buf.getvalue().decode("utf-8")
