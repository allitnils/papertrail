# Papertrail

[![CI](https://github.com/allitnils/papertrail/actions/workflows/ci.yml/badge.svg)](https://github.com/allitnils/papertrail/actions/workflows/ci.yml)
[![CodeQL](https://github.com/allitnils/papertrail/actions/workflows/codeql.yml/badge.svg)](https://github.com/allitnils/papertrail/actions/workflows/codeql.yml)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Papertrail** is a self-hosted academic literature management and citation graph platform. Import papers by PDF upload or DOI, enrich metadata via CrossRef and Semantic Scholar, build searchable vector embeddings, and visualise citation networks as interactive force graphs — all in a single Docker Compose stack.

```mermaid
graph LR
    A[PDF / DOI] --> B[Ingestion Pipeline]
    B --> C[CrossRef + Semantic Scholar]
    B --> D[sentence-transformers\nall-MiniLM-L6-v2]
    C --> E[(PostgreSQL + pgvector)]
    D --> E
    E --> F[FastAPI]
    F --> G[Semantic Search]
    F --> H[Citation Graph\nNetworkX + D3]
    F --> I[Export\nObsidian · Zotero · GraphML]
```

## Features

| Feature | Details |
|---------|---------|
| **Ingest** | PDF upload (PyMuPDF extraction) or DOI import (CrossRef lookup) |
| **Enrich** | CrossRef metadata, Semantic Scholar citations/references, ORCID author disambiguation |
| **Search** | pgvector cosine-distance semantic search with year filters |
| **Graph** | D3 v7 force simulation, PageRank node sizing, label-propagation clustering |
| **Export** | Obsidian markdown vault, Zotero RDF, GraphML |
| **Collections** | Colour-coded paper groups |
| **Async** | FastAPI async routes + Celery workers for background ingestion |
| **Observable** | `/api/health` endpoint, Celery task status, Docker health checks |

## Quickstart

```bash
git clone https://github.com/allitnils/papertrail
cd papertrail
cp .env.example .env          # set CROSSREF_MAILTO=you@example.com
docker compose up -d
docker compose exec api alembic upgrade head
open http://localhost:8080
```

Seed 10 real papers for a demo:

```bash
docker compose exec api python scripts/seed_sample_papers.py
```

## Architecture

```
papertrail/
├── api/               FastAPI app — routers, models, schemas
│   ├── routers/       papers · search · graph · collections · export
│   ├── models/        SQLAlchemy ORM (Paper, Author, Citation, Collection)
│   └── schemas/       Pydantic request/response models
├── ingestion/         Async ingestion pipeline
│   ├── extractors/    PDF (PyMuPDF), DOI normalisation, reference parsing
│   ├── enrichers/     CrossRef, Semantic Scholar, ORCID
│   └── embedders/     sentence-transformers → pgvector
├── graph/             NetworkX graph engine
│   ├── builder.py     ORM → DiGraph
│   ├── metrics.py     PageRank, betweenness, h-index, clustering
│   ├── layout.py      Spring / Kamada-Kawai → D3 x/y coords
│   └── export.py      GraphML, GEXF
├── workers/           Celery tasks (ingest_pdf, enrich_doi, embed_paper)
├── frontend/          Vanilla JS SPA — Library, Search, Graph, Paper views
├── migrations/        Alembic async migrations (pgvector ivfflat index)
├── tests/             pytest-asyncio suite — papers, search, graph, export
└── docker/            api.Dockerfile, worker.Dockerfile, nginx.conf
```

## Configuration

Copy `.env.example` to `.env`. Key variables:

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL asyncpg URL |
| `REDIS_URL` | Redis URL |
| `CROSSREF_MAILTO` | Your email — **required** for CrossRef polite pool |
| `SEMANTIC_SCHOLAR_API_KEY` | Optional — raises rate limit to 10 req/s |
| `EMBEDDING_MODEL` | Default: `all-MiniLM-L6-v2` (384-dim, 22M params, fast) |
| `MAX_UPLOAD_MB` | PDF upload limit (default 50) |

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/papers` | List papers with pagination and title filter |
| `POST` | `/api/papers` | Create paper manually |
| `POST` | `/api/papers/upload` | Upload PDF (async processing) |
| `POST` | `/api/papers/import-doi` | Import by DOI (async processing) |
| `GET` | `/api/search?q=…` | Semantic vector search |
| `GET` | `/api/graph` | Full citation graph (nodes + edges + metrics) |
| `GET` | `/api/graph/{id}/neighborhood` | Local subgraph (configurable depth) |
| `GET` | `/api/export/obsidian/{id}` | Export paper as Obsidian note |
| `GET` | `/api/export/graphml` | Export full graph as GraphML |

Interactive docs: `http://localhost:8000/api/docs`

## Export to Obsidian Vault

Export your entire library to an Obsidian-compatible markdown vault:

```bash
python scripts/export_vault.py --output ~/obsidian/Literature
```

Each paper becomes a note with YAML frontmatter (title, authors, year, DOI, venue, tags), abstract, and blank sections for notes and key points.

## Development

```bash
pip install -e ".[dev]"
docker compose -f docker-compose.dev.yml up postgres redis -d
alembic upgrade head
uvicorn api.main:app --reload      # API with hot reload
celery -A workers.celery_app worker --loglevel=debug  # worker
pytest tests/ -v                   # test suite
```

See [docs/development.md](docs/development.md) for full setup guide.

## Contributing

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Write tests first — the test suite uses `pytest-asyncio` with a real Postgres
4. `ruff check . && ruff format .` before committing
5. Open a PR against `main`

## License

MIT — see [LICENSE](LICENSE).
