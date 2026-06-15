# Architecture

## System Overview

Papertrail is a four-service application: an async FastAPI backend, a Celery worker pool, PostgreSQL with pgvector, and a Redis broker.

```mermaid
graph TD
    Browser["Browser\n(Vanilla JS SPA)"] -->|HTTP| Nginx
    Nginx -->|/api/*| API["FastAPI\n(Python 3.12)"]
    Nginx -->|/*| Static["Static Frontend\n(/frontend)"]
    API --> PG["PostgreSQL 16\n+ pgvector extension"]
    API --> Redis
    API -->|enqueue task| Redis
    Worker["Celery Worker"] -->|dequeue| Redis
    Worker --> PG
    Worker -->|CrossRef API| CrossRef["api.crossref.org"]
    Worker -->|Semantic Scholar API| S2["api.semanticscholar.org"]
    Worker -->|ORCID API| ORCID["pub.orcid.org"]
```

## Components

### API (`api/`)

FastAPI application with five routers:

| Router | Prefix | Purpose |
|--------|--------|---------|
| `papers` | `/api/papers` | CRUD, PDF upload, DOI import |
| `search` | `/api/search` | pgvector semantic search |
| `graph` | `/api/graph` | Citation graph, neighborhood queries |
| `collections` | `/api/collections` | Paper organisation |
| `export` | `/api/export` | Obsidian MD, Zotero RDF, GraphML |

### Ingestion Pipeline (`ingestion/`)

Async pipeline stages:

1. **Extract** — PDF text/metadata (PyMuPDF) or DOI normalisation
2. **Enrich** — CrossRef for structured metadata, Semantic Scholar for citations/references
3. **Disambiguate** — ORCID public API for author identity
4. **Embed** — `all-MiniLM-L6-v2` (384-dim) stored in pgvector `VECTOR(384)` column

### Graph Engine (`graph/`)

- **Builder**: constructs `nx.DiGraph` from ORM objects
- **Metrics**: PageRank, betweenness centrality, in-degree, label propagation clustering
- **Layout**: spring layout (≤200 nodes) or Kamada-Kawai (large graphs) → x/y coords for D3
- **Export**: GraphML and GEXF serialisation via NetworkX

### Workers (`workers/`)

Celery with Redis broker. Three task types:

| Task | Trigger | What it does |
|------|---------|--------------|
| `ingest_pdf_task` | PDF upload | Extract → enrich → embed |
| `enrich_doi_task` | DOI import | CrossRef + S2 → DB record |
| `embed_paper_task` | On demand | Encode abstract, store vector |

### Frontend (`frontend/`)

Single-page application — no framework, no build step. Four views:

- **Library** — paginated paper list, search, PDF upload, DOI import
- **Search** — semantic search with similarity scores and year filters
- **Graph** — D3 v7 force simulation, node radius = PageRank, color = cluster
- **Paper** — detail view with tabs: citations, references, collections; export links

## Data Model

```mermaid
erDiagram
    papers {
        uuid id PK
        string doi UK
        text title
        text abstract
        int year
        string venue
        vector_384 embedding
        int citation_count
        int reference_count
        timestamp created_at
    }
    authors {
        uuid id PK
        string name
        string orcid UK
        string affiliation
    }
    paper_authors {
        uuid id PK
        uuid paper_id FK
        uuid author_id FK
        int position
    }
    citations {
        uuid id PK
        uuid citing_id FK
        uuid cited_id FK
    }
    collections {
        uuid id PK
        string name
        string color
    }
    paper_collections {
        uuid id PK
        uuid paper_id FK
        uuid collection_id FK
    }

    papers ||--o{ paper_authors : has
    authors ||--o{ paper_authors : "appears in"
    papers ||--o{ citations : cites
    papers ||--o{ citations : "cited by"
    papers ||--o{ paper_collections : "grouped in"
    collections ||--o{ paper_collections : contains
```
