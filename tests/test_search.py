"""Search endpoint tests — semantic search requires embeddings to be set."""
import pytest
from unittest.mock import patch
import numpy as np


@pytest.mark.asyncio
async def test_search_endpoint_no_papers(client):
    mock_vec = np.zeros(384, dtype=np.float32)
    with patch("ingestion.embedders.sentence_transformer.get_embedder") as mock_emb:
        mock_emb.return_value.encode.return_value = mock_vec
        resp = await client.get("/api/search?q=machine+learning")
    assert resp.status_code == 200
    data = resp.json()
    assert "results" in data
    assert data["query"] == "machine learning"


@pytest.mark.asyncio
async def test_search_requires_query(client):
    resp = await client.get("/api/search")
    assert resp.status_code == 422
