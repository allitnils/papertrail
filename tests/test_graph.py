"""Unit tests for graph construction and metrics."""
import pytest
import networkx as nx
from unittest.mock import MagicMock
from graph.builder import build_graph
from graph.metrics import compute_metrics, compute_h_index, top_papers_by_pagerank
from graph.layout import compute_layout
from graph.export import export_graphml, export_gexf


def make_paper(id_str, title="Test", year=2020, citations=0):
    p = MagicMock()
    p.id = id_str
    p.doi = f"10.0/{id_str}"
    p.title = title
    p.year = year
    p.citation_count = citations
    return p


def make_citation(citing_id, cited_id):
    c = MagicMock()
    c.citing_id = citing_id
    c.cited_id = cited_id
    return c


class TestGraphBuilder:
    def test_empty_graph(self):
        G = build_graph([], [])
        assert G.number_of_nodes() == 0
        assert G.number_of_edges() == 0

    def test_nodes_only(self):
        papers = [make_paper("a"), make_paper("b"), make_paper("c")]
        G = build_graph(papers, [])
        assert G.number_of_nodes() == 3
        assert G.number_of_edges() == 0

    def test_with_citations(self):
        papers = [make_paper("a"), make_paper("b"), make_paper("c")]
        citations = [make_citation("a", "b"), make_citation("b", "c")]
        G = build_graph(papers, citations)
        assert G.number_of_nodes() == 3
        assert G.number_of_edges() == 2

    def test_dangling_citation_ignored(self):
        papers = [make_paper("a"), make_paper("b")]
        citations = [make_citation("a", "z")]  # z not in papers
        G = build_graph(papers, citations)
        assert G.number_of_edges() == 0


class TestGraphMetrics:
    def test_empty_graph(self):
        G = nx.DiGraph()
        assert compute_metrics(G) == {}

    def test_pagerank_sums_to_one(self):
        papers = [make_paper("a"), make_paper("b"), make_paper("c")]
        citations = [make_citation("a", "b"), make_citation("a", "c")]
        G = build_graph(papers, citations)
        metrics = compute_metrics(G)
        total_pr = sum(m["pagerank"] for m in metrics.values())
        assert abs(total_pr - 1.0) < 0.01

    def test_cluster_assigned(self):
        papers = [make_paper("a"), make_paper("b")]
        G = build_graph(papers, [])
        metrics = compute_metrics(G)
        for m in metrics.values():
            assert "cluster" in m

    def test_betweenness_nonnegative(self):
        papers = [make_paper(str(i)) for i in range(5)]
        citations = [make_citation(str(i), str(i+1)) for i in range(4)]
        G = build_graph(papers, citations)
        metrics = compute_metrics(G)
        for m in metrics.values():
            assert m["betweenness"] >= 0


class TestHIndex:
    def test_classic(self):
        assert compute_h_index([10, 8, 5, 4, 3]) == 4

    def test_empty(self):
        assert compute_h_index([]) == 0

    def test_all_zero(self):
        assert compute_h_index([0, 0, 0]) == 0

    def test_single(self):
        assert compute_h_index([5]) == 1


class TestLayout:
    def test_empty(self):
        assert compute_layout(nx.DiGraph()) == {}

    def test_returns_xy(self):
        papers = [make_paper("a"), make_paper("b")]
        G = build_graph(papers, [make_citation("a", "b")])
        layout = compute_layout(G)
        for node_id, pos in layout.items():
            assert "x" in pos and "y" in pos
            assert isinstance(pos["x"], float)


class TestExport:
    def test_graphml_valid_xml(self):
        papers = [make_paper("a"), make_paper("b")]
        G = build_graph(papers, [make_citation("a", "b")])
        xml = export_graphml(G)
        assert "<?xml" in xml
        assert "graphml" in xml

    def test_gexf_valid_xml(self):
        G = nx.DiGraph()
        G.add_node("x")
        xml = export_gexf(G)
        assert "gexf" in xml
