# Deployment

## Quick Start (Docker Compose)

```bash
# 1. Clone and configure
git clone https://github.com/allitnils/papertrail
cd papertrail
cp .env.example .env
# Edit .env — set CROSSREF_MAILTO to your email

# 2. Start all services
docker compose up -d

# 3. Run database migrations
docker compose exec api alembic upgrade head

# 4. (Optional) seed demo papers
docker compose exec api python scripts/seed_sample_papers.py

# 5. Open the app
open http://localhost:8080
```

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | Yes | — | PostgreSQL asyncpg connection string |
| `REDIS_URL` | Yes | — | Redis connection string |
| `CROSSREF_MAILTO` | Yes | — | Your email for CrossRef polite pool |
| `SEMANTIC_SCHOLAR_API_KEY` | No | `""` | S2 API key (higher rate limits) |
| `EMBEDDING_MODEL` | No | `all-MiniLM-L6-v2` | Sentence-transformers model name |
| `MAX_UPLOAD_MB` | No | `50` | PDF upload size limit |
| `UPLOAD_DIR` | No | `/tmp/papertrail_uploads` | PDF storage directory |
| `CORS_ORIGINS` | No | `["http://localhost:8080"]` | Allowed CORS origins |

## Production Checklist

- [ ] Set `CROSSREF_MAILTO` to a real email — required for CrossRef polite pool
- [ ] Mount a persistent volume for `UPLOAD_DIR` (PDFs are not in the database)
- [ ] Configure `postgres_data` volume backup
- [ ] Put Nginx behind HTTPS (Let's Encrypt / Cloudflare)
- [ ] Set `CORS_ORIGINS` to your actual domain
- [ ] Scale workers: `docker compose up -d --scale worker=4`
- [ ] Monitor Celery with Flower: `celery -A workers.celery_app flower`

## First-run sequence

```bash
# Migrations must run before API serves traffic
docker compose exec api alembic upgrade head

# Verify pgvector extension was created
docker compose exec postgres psql -U papertrail -c "\dx"
# Should show: vector | 0.x.x | public | vector data types and functions

# Verify embedding index
docker compose exec postgres psql -U papertrail -c "\d papers"
# Should show: ix_papers_embedding | ivfflat | embedding vector_cosine_ops
```
