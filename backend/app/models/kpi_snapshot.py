import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import UUIDPKMixin


class KPISnapshot(UUIDPKMixin, Base):
    """Optional pre-computed cache of KPI values for a given metric/period/region."""

    __tablename__ = "kpi_snapshots"
    __table_args__ = (
        UniqueConstraint("metric", "period", "region_id", name="uq_kpi_snapshot_metric_period_region"),
    )

    metric: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    period: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    region_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("regions.id")
    )
    value: Mapped[Decimal] = mapped_column(Numeric(14, 4), nullable=False)
    computed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
