#!/usr/bin/env bash
# Quick health check for all Papertrail services
set -euo pipefail

API_URL="${PAPERTRAIL_API_URL:-http://localhost:8000}"

echo "=== Papertrail Health Check ==="

# API
if curl -sf "${API_URL}/api/health" > /dev/null; then
  echo "✓ API         ${API_URL}/api/health"
else
  echo "✗ API         ${API_URL}/api/health — UNREACHABLE"
  exit 1
fi

# PostgreSQL
if pg_isready -h "${POSTGRES_HOST:-localhost}" -p "${POSTGRES_PORT:-5432}" -U "${POSTGRES_USER:-papertrail}" > /dev/null 2>&1; then
  echo "✓ PostgreSQL  ${POSTGRES_HOST:-localhost}:${POSTGRES_PORT:-5432}"
else
  echo "✗ PostgreSQL  — not ready"
  exit 1
fi

# Redis
if redis-cli -h "${REDIS_HOST:-localhost}" ping > /dev/null 2>&1; then
  echo "✓ Redis       ${REDIS_HOST:-localhost}:6379"
else
  echo "✗ Redis       — not responding"
  exit 1
fi

echo ""
echo "All services healthy."
