#!/usr/bin/env bash
# Repeatable reset/seed process (spec §04): brings the schema to head via Alembic migrations,
# then truncates and repopulates deterministic synthetic data. Safe to run repeatedly.
set -euo pipefail

echo "==> Applying migrations (alembic upgrade head)"
docker compose exec -T backend alembic upgrade head

echo "==> Resetting and seeding deterministic synthetic data"
docker compose exec -T backend python scripts/seed.py

echo "==> Done. Demo accounts: admin@demo.dashboard / analyst@demo.dashboard / manager@demo.dashboard"
echo "    Password for all seeded accounts: DemoPass123!"
