import uuid
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer
from app.models.enums import OrderStatus
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.region import Region


class OrderRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _base_filters(
        self,
        stmt,
        *,
        region_id: uuid.UUID | None,
        customer_id: uuid.UUID | None,
        status: OrderStatus | None,
        date_from: date | None,
        date_to: date | None,
    ):
        if region_id:
            stmt = stmt.where(Order.region_id == region_id)
        if customer_id:
            stmt = stmt.where(Order.customer_id == customer_id)
        if status:
            stmt = stmt.where(Order.status == status)
        if date_from:
            stmt = stmt.where(Order.order_date >= date_from)
        if date_to:
            stmt = stmt.where(Order.order_date <= date_to)
        return stmt

    async def list_filtered(
        self,
        *,
        offset: int,
        limit: int,
        region_id: uuid.UUID | None = None,
        customer_id: uuid.UUID | None = None,
        status: OrderStatus | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> tuple[list[dict], int]:
        line_total = func.coalesce(func.sum(OrderItem.quantity * OrderItem.unit_price), 0)

        stmt = (
            select(
                Order.id,
                Order.order_number,
                Order.customer_id,
                Customer.name.label("customer_name"),
                Order.region_id,
                Region.name.label("region_name"),
                Order.order_date,
                Order.status,
                line_total.label("total_amount"),
            )
            .join(Customer, Customer.id == Order.customer_id)
            .join(Region, Region.id == Order.region_id)
            .outerjoin(OrderItem, OrderItem.order_id == Order.id)
            .group_by(
                Order.id,
                Order.order_number,
                Order.customer_id,
                Customer.name,
                Order.region_id,
                Region.name,
                Order.order_date,
                Order.status,
            )
        )
        stmt = self._base_filters(
            stmt,
            region_id=region_id,
            customer_id=customer_id,
            status=status,
            date_from=date_from,
            date_to=date_to,
        )
        stmt = stmt.order_by(Order.order_date.desc()).offset(offset).limit(limit)

        count_stmt = self._base_filters(
            select(func.count()).select_from(Order),
            region_id=region_id,
            customer_id=customer_id,
            status=status,
            date_from=date_from,
            date_to=date_to,
        )

        rows = (await self.db.execute(stmt)).mappings().all()
        total = (await self.db.execute(count_stmt)).scalar_one()
        return [dict(r) for r in rows], total

    async def get_detail(self, order_id: uuid.UUID) -> dict | None:
        order_stmt = (
            select(
                Order.id,
                Order.order_number,
                Order.customer_id,
                Customer.name.label("customer_name"),
                Order.region_id,
                Region.name.label("region_name"),
                Order.order_date,
                Order.status,
            )
            .join(Customer, Customer.id == Order.customer_id)
            .join(Region, Region.id == Order.region_id)
            .where(Order.id == order_id)
        )
        order_row = (await self.db.execute(order_stmt)).mappings().first()
        if order_row is None:
            return None

        items_stmt = (
            select(
                OrderItem.id,
                OrderItem.product_id,
                Product.name.label("product_name"),
                OrderItem.quantity,
                OrderItem.unit_price,
            )
            .join(Product, Product.id == OrderItem.product_id)
            .where(OrderItem.order_id == order_id)
        )
        items_rows = (await self.db.execute(items_stmt)).mappings().all()
        items = [
            {
                **dict(r),
                "line_total": r["quantity"] * r["unit_price"],
            }
            for r in items_rows
        ]
        total_amount = sum((i["line_total"] for i in items), start=0)
        return {**dict(order_row), "items": items, "total_amount": total_amount}
