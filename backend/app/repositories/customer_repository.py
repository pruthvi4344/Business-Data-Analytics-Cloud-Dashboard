from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.customer import Customer
from app.models.enums import CustomerSegment
from app.models.region import Region


class CustomerRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_filtered(
        self,
        *,
        offset: int,
        limit: int,
        region_id: str | None = None,
        segment: CustomerSegment | None = None,
        search: str | None = None,
        is_active: bool | None = None,
    ) -> tuple[list[Customer], int]:
        stmt = select(Customer).options(joinedload(Customer.region))
        count_stmt = select(func.count()).select_from(Customer)

        if region_id:
            stmt = stmt.where(Customer.region_id == region_id)
            count_stmt = count_stmt.where(Customer.region_id == region_id)
        if segment:
            stmt = stmt.where(Customer.segment == segment)
            count_stmt = count_stmt.where(Customer.segment == segment)
        if is_active is not None:
            stmt = stmt.where(Customer.is_active == is_active)
            count_stmt = count_stmt.where(Customer.is_active == is_active)
        if search:
            pattern = f"%{search.lower()}%"
            stmt = stmt.where(func.lower(Customer.name).like(pattern))
            count_stmt = count_stmt.where(func.lower(Customer.name).like(pattern))

        stmt = stmt.order_by(Customer.name).offset(offset).limit(limit)

        items = list((await self.db.execute(stmt)).scalars().all())
        total = (await self.db.execute(count_stmt)).scalar_one()
        return items, total

    async def region_lookup(self) -> dict:
        result = await self.db.execute(select(Region))
        return {r.id: r.name for r in result.scalars().all()}
