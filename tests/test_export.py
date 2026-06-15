"""Export endpoint tests."""
import pytest


@pytest.mark.asyncio
async def test_export_obsidian(client):
    create_resp = await client.post("/api/papers", json={
        "title": "Export Test Paper",
        "abstract": "Testing the Obsidian export functionality.",
        "year": 2024,
        "doi": "10.9999/export.001",
    })
    paper_id = create_resp.json()["id"]

    resp = await client.get(f"/api/export/obsidian/{paper_id}")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/markdown")
    body = resp.text
    assert "Export Test Paper" in body
    assert "## Abstract" in body
    assert "10.9999/export.001" in body


@pytest.mark.asyncio
async def test_export_zotero_rdf(client):
    create_resp = await client.post("/api/papers", json={
        "title": "Zotero Export Paper",
        "year": 2023,
        "doi": "10.9999/export.002",
    })
    paper_id = create_resp.json()["id"]

    resp = await client.get(f"/api/export/zotero/{paper_id}")
    assert resp.status_code == 200
    assert "rdf" in resp.headers["content-type"]
    assert "Zotero Export Paper" in resp.text


@pytest.mark.asyncio
async def test_export_not_found(client):
    resp = await client.get("/api/export/obsidian/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404
