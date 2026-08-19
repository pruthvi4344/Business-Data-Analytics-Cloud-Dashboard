import uuid
from datetime import date, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import CustomerSegment
from app.repositories.kpi_repository import KPIRepository
from app.schemas.kpi import KPISummaryResponse, KPITrendPoint, KPITrendsResponse, KPIValue
from app.services.kpi_definitions import KPI_DEFINITIONS

DEFAULT_WINDOW_DAYS = 30


def resolve_range(date_from: date | None, date_to: date | None) -> tuple[date, date]:
    if date_to is None:
        date_to = date.today()
    if date_from is None:
        date_from = date_to - timedelta(days=DEFAULT_WINDOW_DAYS - 1)
    return date_from, date_to


def _prior_range(date_from: date, date_to: date) -> tuple[date, date]:
    length = (date_to - date_from).days + 1
    prior_end = date_from - timedelta(days=1)
    prior_start = prior_end - timedelta(days=length - 1)
    return prior_start, prior_end


def _build_kpi(metric: str, value: float | None, *, unit: str, period_start, period_end, freshness=None) -> KPIValue:
    meta = KPI_DEFINITIONS[metric]
    return KPIValue(
        metric=metric,
        label=meta["label"],
        value=value,
        unit=unit,
        period_start=str(period_start) if period_start else None,
        period_end=str(period_end) if period_end else None,
        formula=meta["formula"],
        definition=meta["definition"],
        source_tables=meta["source_tables"],
        filters=meta["filters"],
        null_behavior=meta["null_behavior"],
        refresh_strategy=meta["refresh_strategy"],
        timezone=meta["timezone"],
        freshness=freshness,
    )


async def get_summary(
    db: AsyncSession,
    *,
    region_id: uuid.UUID | None,
    segment: CustomerSegment | None,
    date_from: date | None,
    date_to: date | None,
) -> KPISummaryResponse:
    date_from, date_to = resolve_range(date_from, date_to)
    prior_from, prior_to = _prior_range(date_from, date_to)

    repo = KPIRepository(db)

    revenue, orders = await repo.revenue_and_orders(
        region_id=region_id, segment=segment, date_from=date_from, date_to=date_to
    )
    prior_revenue, _ = await repo.revenue_and_orders(
        region_id=region_id, segment=segment, date_from=prior_from, date_to=prior_to
    )
    customers = await repo.active_customer_count(
        region_id=region_id, segment=segment, date_from=date_from, date_to=date_to
    )
    target = await repo.target_revenue(region_id=region_id, date_from=date_from, date_to=date_to)
    quality, latest_run = await repo.quality_rate(date_from=date_from, date_to=date_to)

    aov = (revenue / orders) if orders > 0 else 0.0
    attainment = (revenue / target * 100) if target else None
    growth = ((revenue - prior_revenue) / prior_revenue * 100) if prior_revenue else None

    return KPISummaryResponse(
        revenue=_build_kpi("revenue", revenue, unit="currency", period_start=date_from, period_end=date_to),
        orders=_build_kpi("orders", orders, unit="count", period_start=date_from, period_end=date_to),
        aov=_build_kpi("aov", aov, unit="currency", period_start=date_from, period_end=date_to),
        customers=_build_kpi("customers", customers, unit="count", period_start=date_from, period_end=date_to),
        target_attainment=_build_kpi(
            "target_attainment", attainment, unit="percent", period_start=date_from, period_end=date_to
        ),
        revenue_growth=_build_kpi(
            "revenue_growth", growth, unit="percent", period_start=prior_from, period_end=date_to
        ),
        quality_rate=_build_kpi(
            "quality_rate",
            quality,
            unit="percent",
            period_start=date_from,
            period_end=date_to,
            freshness=latest_run,
        ),
    )


async def get_trends(
    db: AsyncSession,
    *,
    region_id: uuid.UUID | None,
    segment: CustomerSegment | None,
    date_from: date | None,
    date_to: date | None,
    granularity: str,
) -> KPITrendsResponse:
    if granularity not in {"day", "week", "month"}:
        granularity = "month"
    date_from, date_to = resolve_range(date_from, date_to)
    repo = KPIRepository(db)
    rows = await repo.revenue_series(
        region_id=region_id,
        segment=segment,
        date_from=date_from,
        date_to=date_to,
        granularity=granularity,
    )
    points = [
        KPITrendPoint(
            period=row["period"].date().isoformat() if isinstance(row["period"], datetime) else str(row["period"]),
            revenue=float(row["revenue"]),
            orders=int(row["orders"]),
        )
        for row in rows
    ]
    return KPITrendsResponse(granularity=granularity, points=points)
