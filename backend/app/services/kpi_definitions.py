"""
Single source of truth for KPI metadata (spec §08). Both the API response (for the frontend's
Metric Definition Drawer) and docs/kpi-lineage.md are generated from this registry so the UI
copy and the documentation can never drift apart.
"""

KPI_DEFINITIONS: dict[str, dict] = {
    "revenue": {
        "label": "Revenue",
        "formula": "SUM(order_items.quantity * order_items.unit_price)",
        "definition": "Total revenue recognized across eligible orders (status != CANCELLED) in the selected period.",
        "source_tables": ["orders", "order_items"],
        "filters": ["date range (order_date)", "region", "customer segment"],
        "null_behavior": "Orders with no line items contribute 0 to the sum.",
        "refresh_strategy": "Computed on demand from live warehouse tables (no caching).",
        "timezone": "order_date is a naive calendar date (UTC ingestion); no per-row time-of-day component.",
    },
    "orders": {
        "label": "Orders",
        "formula": "COUNT(DISTINCT orders.id) WHERE status != 'CANCELLED'",
        "definition": "Count of eligible (non-cancelled) orders placed in the selected period.",
        "source_tables": ["orders"],
        "filters": ["date range (order_date)", "region", "customer segment"],
        "null_behavior": "N/A — count-based metric.",
        "refresh_strategy": "Computed on demand.",
        "timezone": "order_date is a naive calendar date.",
    },
    "aov": {
        "label": "Average Order Value",
        "formula": "revenue / orders (0 when orders = 0)",
        "definition": "Mean revenue per eligible order in the selected period.",
        "source_tables": ["orders", "order_items"],
        "filters": ["date range (order_date)", "region", "customer segment"],
        "null_behavior": "Returns 0 rather than dividing by zero when there are no eligible orders.",
        "refresh_strategy": "Derived from revenue and orders at request time.",
        "timezone": "order_date is a naive calendar date.",
    },
    "customers": {
        "label": "Active Customers",
        "formula": "COUNT(DISTINCT customers.id) with >=1 eligible order in period AND customers.is_active = true",
        "definition": "Distinct active customers who placed at least one eligible order in the selected period.",
        "source_tables": ["customers", "orders"],
        "filters": ["date range (order_date)", "region", "customer segment"],
        "null_behavior": "Customers with zero orders in the period are excluded, not counted as zero.",
        "refresh_strategy": "Computed on demand.",
        "timezone": "order_date is a naive calendar date.",
    },
    "target_attainment": {
        "label": "Target Attainment",
        "formula": "actual_revenue / target_revenue * 100",
        "definition": "Revenue achieved against the planning target for the same region(s) and period(s).",
        "source_tables": ["orders", "order_items", "targets"],
        "filters": ["date range (mapped to monthly target periods)", "region"],
        "null_behavior": "Returns null when no target row exists for the scope instead of dividing by zero.",
        "refresh_strategy": "Computed on demand; targets are planning data entered per region/month.",
        "timezone": "targets.period is the first day of the target month.",
    },
    "revenue_growth": {
        "label": "Revenue Growth",
        "formula": "(current_period_revenue - prior_period_revenue) / prior_period_revenue * 100",
        "definition": "Percentage change in revenue versus the immediately preceding period of equal length.",
        "source_tables": ["orders", "order_items"],
        "filters": ["date range (order_date)", "region", "customer segment"],
        "null_behavior": "Returns null when the prior period had zero revenue.",
        "refresh_strategy": "Computed on demand from two adjacent window queries.",
        "timezone": "order_date is a naive calendar date.",
    },
    "quality_rate": {
        "label": "Data Quality Rate",
        "formula": "SUM(accepted_records) / SUM(total_records) * 100 across validation runs in scope",
        "definition": "Share of ingested records that passed validation across completed runs in the selected period.",
        "source_tables": ["validation_runs"],
        "filters": ["date range (validation_runs.completed_at)"],
        "null_behavior": "Returns null when no completed validation run exists in scope.",
        "refresh_strategy": "Computed on demand from the validation_runs table (updated after every import).",
        "timezone": "completed_at is stored with timezone (UTC).",
    },
}
