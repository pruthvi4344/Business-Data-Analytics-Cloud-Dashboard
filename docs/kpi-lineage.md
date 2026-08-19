# KPI Lineage

This is the human-readable mirror of `backend/app/services/kpi_definitions.py`, which is the
single source of truth the API actually serves (and what the frontend's Metric Definition Drawer
renders). If this document and the API ever disagree, trust the API — regenerate this file from
`KPI_DEFINITIONS` instead of hand-editing it out of sync.

All seven KPIs are computed on demand from live warehouse tables (no materialized cache); the
optional `kpi_snapshots` table exists in the schema for future caching but is not currently
written to.

## Revenue
- **Formula**: `SUM(order_items.quantity * order_items.unit_price)`
- **Source tables**: `orders`, `order_items`
- **Joins**: `order_items.order_id = orders.id`
- **Filters**: date range on `orders.order_date`; optional `region_id`; optional customer
  `segment` (requires a join to `customers`)
- **Eligibility**: only orders with `status != 'CANCELLED'`
- **Null behavior**: orders with no line items contribute 0
- **Timezone/date semantics**: `order_date` is a naive calendar date (no time-of-day component)
- **Test fixture**: `backend/tests/integration/test_kpi_repository.py::test_revenue_and_orders_excludes_cancelled_orders`

## Orders
- **Formula**: `COUNT(DISTINCT orders.id) WHERE status != 'CANCELLED'`
- **Source tables**: `orders`
- **Filters**: same as Revenue
- **Test fixture**: `test_revenue_and_orders_excludes_cancelled_orders`, `test_revenue_and_orders_zero_order_guard`

## AOV (Average Order Value)
- **Formula**: `revenue / orders`, returns `0` when `orders = 0` (zero-order guard)
- **Source tables**: derived from Revenue and Orders at request time, no separate query
- **Test fixture**: `test_revenue_and_orders_zero_order_guard`

## Customers (Active Customers)
- **Formula**: `COUNT(DISTINCT customers.id)` where the customer has ≥1 eligible order in the
  period **and** `customers.is_active = true`
- **Source tables**: `customers`, `orders`
- **Null behavior**: customers with zero orders in the period are excluded, not counted as zero
- **Distinctness test**: `test_active_customer_count_is_distinct` — two orders from the same
  customer count once

## Target Attainment
- **Formula**: `actual_revenue / target_revenue * 100`
- **Source tables**: `orders`, `order_items`, `targets`
- **Filters**: date range maps to `targets.period` (first-of-month); optional `region_id`
- **Null behavior**: returns `null` (not divide-by-zero) when no target row exists for the scope
- **Test fixture**: `test_target_attainment_fixture` — 350 revenue / 700 target = 50%

## Revenue Growth
- **Formula**: `(current_period_revenue - prior_period_revenue) / prior_period_revenue * 100`
- **Prior period**: the immediately preceding window of equal length (e.g. a 28-day window ending
  Feb 28 compares against Jan 4–31)
- **Null behavior**: returns `null` when the prior period had zero revenue
- **Test fixture**: `backend/tests/unit/test_kpi_service_ranges.py` (`_prior_range` unit tests)

## Quality Rate
- **Formula**: `SUM(accepted_records) / SUM(total_records) * 100` across `validation_runs` with
  `completed_at` inside scope
- **Source tables**: `validation_runs`
- **Null behavior**: `null` when no completed run exists in scope
- **Timezone**: `completed_at` is stored with timezone (UTC)

## Filters available on `/kpis/summary` and `/kpis/trends`
`region_id`, `segment`, `date_from`, `date_to` — trends additionally accept `granularity`
(`day` | `week` | `month`, default `month`).
