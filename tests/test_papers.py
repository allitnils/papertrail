import pytest
import pytest_asyncio


@pytest.mark.asyncio
async def test_create_paper(client):
    resp = await client.post("/api/papers", json={
        "title": "Phenomenology of Remote Work",
        "abstract": "An investigation of liminal spaces in distributed organisations.",
        "year": 2024,
        "doi": "10.9999/test.001",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Phenomenology of Remote Work"
    assert data["doi"] == "10.9999/test.001"
    assert "id" in data


@pytest.mark.asyncio
async def test_list_papers(client):
    resp = await client.get("/api/papers")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_get_paper(client):
    create_resp = await client.post("/api/papers", json={
        "title": "Test Paper for Retrieval",
        "year": 2023,
        "doi": "10.9999/test.002",
    })
    paper_id = create_resp.json()["id"]

    resp = await client.get(f"/api/papers/{paper_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == paper_id


@pytest.mark.asyncio
async def test_get_paper_not_found(client):
    resp = await client.get("/api/papers/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_update_paper(client):
    create_resp = await client.post("/api/papers", json={
        "title": "Original Title",
        "doi": "10.9999/test.003",
    })
    paper_id = create_resp.json()["id"]

    resp = await client.patch(f"/api/papers/{paper_id}", json={"title": "Updated Title"})
    assert resp.status_code == 200
    assert resp.json()["title"] == "Updated Title"


@pytest.mark.asyncio
async def test_delete_paper(client):
    create_resp = await client.post("/api/papers", json={
        "title": "To Be Deleted",
        "doi": "10.9999/test.004",
    })
    paper_id = create_resp.json()["id"]

    resp = await client.delete(f"/api/papers/{paper_id}")
    assert resp.status_code == 204

    resp = await client.get(f"/api/papers/{paper_id}")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_search_papers_by_title(client):
    await client.post("/api/papers", json={"title": "Unique Quantum Topology Paper", "doi": "10.9999/test.005"})
    resp = await client.get("/api/papers?q=Quantum+Topology")
    assert resp.status_code == 200
    data = resp.json()
    assert any("Quantum" in p["title"] for p in data["items"])


@pytest.mark.asyncio
async def test_duplicate_doi_returns_409(client):
    payload = {"title": "Duplicate DOI Test", "doi": "10.9999/test.dup"}
    await client.post("/api/papers", json=payload)
    resp = await client.post("/api/papers", json=payload)
    assert resp.status_code == 409
