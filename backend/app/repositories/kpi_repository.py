import uuid
from datetime import date

from sqlalchemy import Date, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer
from app.models.enums import CustomerSegment, OrderStatus, ValidationRunStatus
from app.models.order import Order, OrderItem
from app.models.target import Target
from app.models.validation import ValidationRun

ELIGIBLE_STATUSES = [s for s in OrderStatus if s != OrderStatus.CANCELLED]


class KPIRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _order_scope(
        self,
        stmt,
        *,
        region_id: uuid.UUID | None,
        segment: CustomerSegment | None,
        date_from: date | None,
        date_to: date | None,
        customer_joined: bool = False,
    ):
        if segment and not customer_joined:
            stmt = stmt.join(Customer, Customer.id == Order.customer_id)
        if region_id:
            stmt = stmt.where(Order.region_id == region_id)
        if segment:
            stmt = stmt.where(Customer.segment == segment)
        if date_from:
            stmt = stmt.where(Order.order_date >= date_from)
        if date_to:
            stmt = stmt.where(Order.order_date <= date_to)
        return stmt.where(Order.status.in_(ELIGIBLE_STATUSES))

    async def revenue_and_orders(
        self,
        *,
        region_id: uuid.UUID | None,
        segment: CustomerSegment | None,
        date_from: date | None,
        date_to: date | None,
    ) -> tuple[float, int]:
        stmt = (
            select(
                func.coalesce(func.sum(OrderItem.quantity * OrderItem.unit_price), 0),
                func.count(func.distinct(Order.id)),
            )
            .select_from(Order)
            .join(OrderItem, OrderItem.order_id == Order.id, isouter=True)
        )
        if segment:
            stmt = stmt.join(Customer, Customer.id == Order.customer_id)
        stmt = self._order_scope(
            stmt,
            region_id=region_id,
            segment=segment,
            date_from=date_from,
            date_to=date_to,
            customer_joined=True,
        )
        revenue, orders = (await self.db.execute(stmt)).one()
        return float(revenue), int(orders)

    async def active_customer_count(
        self,
        *,
        region_id: uuid.UUID | None,
        segment: CustomerSegment | None,
        date_from: date | None,
        date_to: date | None,
    ) -> int:
        stmt = (
            select(func.count(func.distinct(Order.customer_id)))
            .select_from(Order)
            .join(Customer, Customer.id == Order.customer_id)
            .where(Customer.is_active.is_(True))
        )
        stmt = self._order_scope(
            stmt,
            region_id=region_id,
            segment=segment,
            date_from=date_from,
            date_to=date_to,
            customer_joined=True,
        )
        return int((await self.db.execute(stmt)).scalar_one())

    async def target_revenue(
        self, *, region_id: uuid.UUID | None, date_from: date | None, date_to: date | None
    ) -> float | None:
        stmt = select(func.sum(Target.target_revenue))
        if region_id:
            stmt = stmt.where(Target.region_id == region_id)
        if date_from:
            stmt = stmt.where(Target.period >= date_from.replace(day=1))
        if date_to:
            stmt = stmt.where(Target.period <= date_to)
        total = (await self.db.execute(stmt)).scalar_one()
        return float(total) if total is not None else None

    async def quality_rate(
        self, *, date_from: date | None, date_to: date | None
    ) -> tuple[float | None, date | None]:
        stmt = select(
            func.sum(ValidationRun.accepted_records),
            func.sum(ValidationRun.total_records),
            func.max(ValidationRun.completed_at),
        ).where(ValidationRun.status != ValidationRunStatus.RUNNING)
        if date_from:
            stmt = stmt.where(cast(ValidationRun.completed_at, Date) >= date_from)
        if date_to:
            stmt = stmt.where(cast(ValidationRun.completed_at, Date) <= date_to)
        accepted, total, latest = (await self.db.execute(stmt)).one()
        if not total:
            return None, latest
        return (float(accepted or 0) / float(total)) * 100, latest

    async def revenue_series(
        self,
        *,
        region_id: uuid.UUID | None,
        segment: CustomerSegment | None,
        date_from: date,
        date_to: date,
        granularity: str,
    ) -> list[dict]:
        bucket = func.date_trunc(granularity, Order.order_date)
        stmt = (
            select(
                bucket.label("period"),
                func.coalesce(func.sum(OrderItem.quantity * OrderItem.unit_price), 0).label("revenue"),
                func.count(func.distinct(Order.id)).label("orders"),
            )
            .select_from(Order)
            .join(OrderItem, OrderItem.order_id == Order.id, isouter=True)
        )
        if segment:
            stmt = stmt.join(Customer, Customer.id == Order.customer_id)
        stmt = self._order_scope(
            stmt,
            region_id=region_id,
            segment=segment,
            date_from=date_from,
            date_to=date_to,
            customer_joined=True,
        )
        stmt = stmt.group_by(bucket).order_by(bucket)
        rows = (await self.db.execute(stmt)).mappings().all()
        return [dict(r) for r in rows]
