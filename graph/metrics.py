"""Graph analytics: PageRank, betweenness centrality, clustering, h-index."""
from __future__ import annotations
import networkx as nx


def compute_metrics(G: nx.DiGraph) -> dict[str, dict]:
    if G.number_of_nodes() == 0:
        return {}

    pagerank = nx.pagerank(G, alpha=0.85, max_iter=200)

    if G.number_of_nodes() <= 500:
        betweenness = nx.betweenness_centrality(G, normalized=True)
    else:
        betweenness = nx.betweenness_centrality(G, k=min(100, G.number_of_nodes()), normalized=True)

    undirected = G.to_undirected()
    communities = nx.community.label_propagation_communities(undirected)
    cluster_map: dict[str, int] = {}
    for cluster_id, community in enumerate(communities):
        for node in community:
            cluster_map[node] = cluster_id

    in_degrees = dict(G.in_degree())

    metrics = {}
    for node in G.nodes():
        metrics[node] = {
            "pagerank": pagerank.get(node, 0.0),
            "betweenness": betweenness.get(node, 0.0),
            "in_degree": in_degrees.get(node, 0),
            "cluster": cluster_map.get(node, 0),
        }

    return metrics


def compute_h_index(citation_counts: list[int]) -> int:
    """Compute h-index from a list of per-paper citation counts."""
    sorted_counts = sorted(citation_counts, reverse=True)
    h = 0
    for i, count in enumerate(sorted_counts):
        if count >= i + 1:
            h = i + 1
        else:
            break
    return h


def top_papers_by_pagerank(metrics: dict[str, dict], n: int = 10) -> list[tuple[str, float]]:
    return sorted(
        [(node_id, m["pagerank"]) for node_id, m in metrics.items()],
        key=lambda x: x[1],
        reverse=True,
    )[:n]
