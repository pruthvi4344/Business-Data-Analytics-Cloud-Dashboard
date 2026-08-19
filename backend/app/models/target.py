import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDPKMixin


class Target(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "targets"
    __table_args__ = (
        UniqueConstraint("region_id", "period", name="uq_targets_region_period"),
    )

    region_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("regions.id"), nullable=False, index=True
    )
    period: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    target_revenue: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
