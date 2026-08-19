from datetime import datetime

from pydantic import BaseModel


class KPIValue(BaseModel):
    metric: str
    label: str
    value: float | None
    unit: str
    period_start: str | None
    period_end: str | None
    formula: str
    definition: str
    source_tables: list[str]
    filters: list[str]
    null_behavior: str
    refresh_strategy: str
    timezone: str
    freshness: datetime | None = None


class KPISummaryResponse(BaseModel):
    revenue: KPIValue
    orders: KPIValue
    aov: KPIValue
    customers: KPIValue
    target_attainment: KPIValue
    revenue_growth: KPIValue
    quality_rate: KPIValue


class KPITrendPoint(BaseModel):
    period: str
    revenue: float
    orders: int


class KPITrendsResponse(BaseModel):
    granularity: str
    points: list[KPITrendPoint]
