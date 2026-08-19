from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product


class ProductRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_filtered(
        self,
        *,
        offset: int,
        limit: int,
        category: str | None = None,
        search: str | None = None,
        is_active: bool | None = None,
    ) -> tuple[list[Product], int]:
        stmt = select(Product)
        count_stmt = select(func.count()).select_from(Product)

        if category:
            stmt = stmt.where(Product.category == category)
            count_stmt = count_stmt.where(Product.category == category)
        if is_active is not None:
            stmt = stmt.where(Product.is_active == is_active)
            count_stmt = count_stmt.where(Product.is_active == is_active)
        if search:
            pattern = f"%{search.lower()}%"
            stmt = stmt.where(func.lower(Product.name).like(pattern))
            count_stmt = count_stmt.where(func.lower(Product.name).like(pattern))

        stmt = stmt.order_by(Product.name).offset(offset).limit(limit)

        items = list((await self.db.execute(stmt)).scalars().all())
        total = (await self.db.execute(count_stmt)).scalar_one()
        return items, total
