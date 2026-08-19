import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        return await self.db.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(select(User).where(User.email == email.lower()))
        return result.scalar_one_or_none()

    async def list_all(self, offset: int, limit: int) -> tuple[list[User], int]:
        result = await self.db.execute(
            select(User).order_by(User.created_at.desc()).offset(offset).limit(limit)
        )
        items = list(result.scalars().all())
        total = (await self.db.execute(select(func.count()).select_from(User))).scalar_one()
        return items, total

    async def create(self, user: User) -> User:
        self.db.add(user)
        await self.db.flush()
        return user
