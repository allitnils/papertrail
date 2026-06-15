"""Compute 2D layout coordinates for citation graph visualisation."""
from __future__ import annotations
import networkx as nx


def compute_layout(G: nx.DiGraph, scale: float = 800.0) -> dict[str, dict[str, float]]:
    if G.number_of_nodes() == 0:
        return {}

    if G.number_of_nodes() <= 200:
        pos = nx.spring_layout(G, k=2.0, iterations=50, seed=42)
    else:
        # Faster layout for large graphs
        pos = nx.kamada_kawai_layout(G)

    result = {}
    for node_id, (x, y) in pos.items():
        result[node_id] = {
            "x": float(x) * scale,
            "y": float(y) * scale,
        }
    return result
