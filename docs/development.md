# Development Guide

## Prerequisites

- Python 3.12+
- Docker + Docker Compose (for Postgres + Redis)
- Node.js not required — frontend is plain JS with no build step

## Local Setup

```bash
# 1. Clone
git clone https://github.com/allitnils/papertrail
cd papertrail

# 2. Python environment
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# 3. Start infrastructure only
docker compose -f docker-compose.dev.yml up postgres redis -d

# 4. Configure
cp .env.example .env
# Set DATABASE_URL, REDIS_URL, CROSSREF_MAILTO

# 5. Run migrations
alembic upgrade head

# 6. Start API with hot reload
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# 7. Start worker (separate terminal)
celery -A workers.celery_app worker --loglevel=debug --concurrency=2

# 8. Serve frontend
python -m http.server 8080 --directory frontend
```

## Running Tests

```bash
# Unit tests only (no DB required)
pytest tests/test_ingestion.py tests/test_graph.py -v

# All tests (requires Postgres + pgvector running)
pytest tests/ -v

# With coverage
pytest tests/ --cov=api --cov=ingestion --cov=graph --cov-report=term-missing
```

## Code Style

```bash
# Lint
ruff check .

# Auto-fix
ruff check --fix .

# Format
ruff format .
```

## Adding a new API endpoint

1. Add route to the relevant file in `api/routers/`
2. Add request/response schemas to `api/schemas/`
3. Write tests in `tests/test_<router>.py`
4. Update `docs/api-reference.md`

## Database migrations

```bash
# Generate migration after model changes
alembic revision --autogenerate -m "describe the change"

# Apply
alembic upgrade head

# Rollback one step
alembic downgrade -1
```

## Adding a new ingestion enricher

1. Create `ingestion/enrichers/your_source.py`
2. Implement a client class with `fetch(doi)` or `search(query)` method
3. Add call to `ingestion/pipeline.py` in the `_enrich_and_embed` function
4. Mock HTTP calls in `tests/test_ingestion.py`
