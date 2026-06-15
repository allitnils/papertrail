"""Unit tests for ingestion extractors — all HTTP calls are mocked."""
import pytest
from unittest.mock import patch, MagicMock

from ingestion.extractors.references import parse_references, RawReference
from ingestion.extractors.doi import _normalise_doi, _extract_year, _extract_authors


class TestReferenceParser:
    def test_parse_empty(self):
        assert parse_references("") == []

    def test_parse_no_reference_section(self):
        assert parse_references("Just some text without references.") == []

    def test_parse_basic_references(self):
        text = """
Abstract
Some content here.

References

[1] Smith, J. (2020). "A foundational study of systems". Journal of Systems, 1(1), 1-10. doi:10.1000/xyz123

[2] Jones, A. & Brown, B. (2019). "Network topology in modern infrastructure". IEEE, 2019. doi:10.2000/abc456
"""
        refs = parse_references(text)
        assert len(refs) >= 1
        doi_refs = [r for r in refs if r.doi]
        assert any("10.1000" in r.doi for r in doi_refs)

    def test_doi_extraction(self):
        text = """
References

1. Author A (2021). Title here. doi:10.3000/test.2021
"""
        refs = parse_references(text)
        doi_refs = [r for r in refs if r.doi]
        assert doi_refs

    def test_year_extraction(self):
        text = """
References

1. Author B (2022). Some great paper about stuff, published in 2022.
"""
        refs = parse_references(text)
        year_refs = [r for r in refs if r.year]
        assert any(r.year == 2022 for r in year_refs)


class TestDOIUtils:
    def test_normalise_doi_plain(self):
        assert _normalise_doi("10.1038/nature12373") == "10.1038/nature12373"

    def test_normalise_doi_url(self):
        assert _normalise_doi("https://doi.org/10.1038/nature12373") == "10.1038/nature12373"

    def test_extract_year_published_print(self):
        data = {"published-print": {"date-parts": [[2021, 3, 15]]}}
        assert _extract_year(data) == 2021

    def test_extract_year_issued(self):
        data = {"issued": {"date-parts": [[2019]]}}
        assert _extract_year(data) == 2019

    def test_extract_year_missing(self):
        assert _extract_year({}) is None

    def test_extract_authors(self):
        data = {"author": [{"given": "Jane", "family": "Smith"}, {"given": "Bob", "family": "Jones"}]}
        authors = _extract_authors(data)
        assert "Jane Smith" in authors
        assert "Bob Jones" in authors

    def test_extract_authors_empty(self):
        assert _extract_authors({}) == []


class TestCrossRefClient:
    @patch("ingestion.enrichers.crossref.urllib.request.urlopen")
    def test_fetch_success(self, mock_urlopen):
        import json
        mock_resp = MagicMock()
        mock_resp.__enter__ = lambda s: s
        mock_resp.__exit__ = MagicMock(return_value=False)
        mock_resp.status = 200
        mock_resp.read.return_value = json.dumps({
            "message": {
                "title": ["Test Paper"],
                "author": [{"given": "Alice", "family": "Researcher"}],
                "published-print": {"date-parts": [[2023]]},
            }
        }).encode()
        mock_urlopen.return_value = mock_resp

        from ingestion.enrichers.crossref import CrossRefClient
        client = CrossRefClient()
        result = client.fetch("10.1234/test")
        assert result["title"] == ["Test Paper"]

    @patch("ingestion.enrichers.crossref.urllib.request.urlopen")
    def test_fetch_network_error(self, mock_urlopen):
        mock_urlopen.side_effect = Exception("Network error")
        from ingestion.enrichers.crossref import CrossRefClient
        client = CrossRefClient()
        result = client.fetch("10.1234/bad")
        assert result is None
