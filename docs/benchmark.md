# Performance Experiment

Status: **not yet executed in this session** — Docker access was unavailable when this document
was drafted. This records the exact method that will be followed; the results table below is
filled in from the actual `k6` output once the run happens, never estimated.

## Method (spec §09)

1. **Workload**: `load-tests/kpi_summary_workload.js` — 10 constant virtual users hitting
   `GET /kpis/summary?date_from=2024-01-01&date_to=2026-12-31` for 30 seconds against the seeded
   ~800-order warehouse. This is the single most expensive read on the dashboard: it aggregates
   `order_items` joined to `orders` (and optionally `customers`) across the widest possible date
   range.
2. **Baseline**: run the workload as-is against the schema produced by the first Alembic
   migration, record p50/p95/p99 from k6's summary output.
3. **Profile**: use `EXPLAIN ANALYZE` on the underlying query
   (`app/repositories/kpi_repository.py::revenue_and_orders`) to find the bottleneck.
4. **Optimize**: apply one justified, targeted change (e.g. a composite index matching the
   actual filter/join columns) via a new Alembic migration — not a schema rewrite.
5. **Repeat the identical workload** (same k6 script, same VUs/duration, same seeded data) and
   record p50/p95/p99 again.
6. **Document environment and commit**: record hardware/Docker resource limits and the exact git
   commit both runs were measured against.
7. **Publish only the verified improvement** — if the change doesn't help, that's the reported
   result.

## Environment

| | |
| --- | --- |
| Commit (baseline) | *pending* |
| Commit (optimized) | *pending* |
| Docker Desktop resources | *pending* |
| Postgres | 16-alpine, default `docker-compose.yml` settings, no tuning |
| Seeded data volume | 3 users, 4 regions, 60 customers, 30 products, ~800 orders, 1–4 line items each |

## Results

| Run | p50 | p95 | p99 | Notes |
| --- | --- | --- | --- | --- |
| Baseline | *pending* | *pending* | *pending* | |
| Optimized | *pending* | *pending* | *pending* | |

## Verified improvement

*Pending execution — see status note above.*
