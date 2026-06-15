# API Reference

Interactive docs at `http://localhost:8000/api/docs` (Swagger UI) or `/api/redoc` (ReDoc).

## Papers

### List papers
```
GET /api/papers?page=1&size=20&q=machine+learning&year=2023
```

### Create paper
```bash
curl -X POST http://localhost:8000/api/papers \
  -H 'Content-Type: application/json' \
  -d '{"title": "My Paper", "doi": "10.1234/test", "year": 2024}'
```

### Upload PDF
```bash
curl -X POST http://localhost:8000/api/papers/upload \
  -F 'file=@paper.pdf'
# Returns: {"task_id": "...", "file_id": "...", "status": "queued"}
```

### Import by DOI
```bash
curl -X POST http://localhost:8000/api/papers/import-doi \
  -H 'Content-Type: application/json' \
  -d '{"doi": "10.1038/nature12373"}'
# Returns: {"task_id": "...", "doi": "...", "status": "queued"}
```

### Get, update, delete
```
GET    /api/papers/{id}
PATCH  /api/papers/{id}   {"title": "New title"}
DELETE /api/papers/{id}
```

## Search

### Semantic search
```bash
curl 'http://localhost:8000/api/search?q=phenomenology+of+embodied+cognition&limit=10&year_from=2015'
```
Returns papers ranked by cosine similarity to the query embedding. Requires abstracts + embeddings to be computed.

## Graph

### Full citation graph
```
GET /api/graph
```

### Paper neighborhood (depth 1 or 2)
```
GET /api/graph/{paper_id}/neighborhood?depth=2
```

### Add citation link
```bash
curl -X POST http://localhost:8000/api/graph/citations \
  -H 'Content-Type: application/json' \
  -d '{"citing_id": "uuid-a", "cited_id": "uuid-b"}'
```

## Collections

```
GET    /api/collections
POST   /api/collections        {"name": "My Reading List", "color": "#6366f1"}
POST   /api/collections/{id}/papers/{paper_id}
DELETE /api/collections/{id}/papers/{paper_id}
DELETE /api/collections/{id}
```

## Export

```
GET /api/export/obsidian/{paper_id}     → Markdown file (download)
GET /api/export/zotero/{paper_id}       → Zotero RDF/XML (download)
GET /api/export/graphml                 → Full graph GraphML (download)
```

## Health

```
GET /api/health  → {"status": "ok", "version": "0.1.0"}
```
