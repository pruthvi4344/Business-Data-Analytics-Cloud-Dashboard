import uuid

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog
from app.models.user import User


class AuditRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_filtered(
        self,
        *,
        offset: int,
        limit: int,
        action_prefixes: list[str] | None = None,
        actor_user_id: uuid.UUID | None = None,
    ) -> tuple[list[dict], int]:
        stmt = (
            select(
                AuditLog.id,
                AuditLog.actor_user_id,
                User.email.label("actor_email"),
                AuditLog.action,
                AuditLog.target_type,
                AuditLog.target_id,
                AuditLog.context,
                AuditLog.created_at,
            )
            .outerjoin(User, User.id == AuditLog.actor_user_id)
        )
        count_stmt = select(func.count()).select_from(AuditLog)

        if actor_user_id is not None:
            stmt = stmt.where(AuditLog.actor_user_id == actor_user_id)
            count_stmt = count_stmt.where(AuditLog.actor_user_id == actor_user_id)
        elif action_prefixes:
            conditions = [AuditLog.action.like(f"{p}%") for p in action_prefixes]
            stmt = stmt.where(or_(*conditions))
            count_stmt = count_stmt.where(or_(*conditions))

        stmt = stmt.order_by(AuditLog.created_at.desc()).offset(offset).limit(limit)

        rows = (await self.db.execute(stmt)).mappings().all()
        total = (await self.db.execute(count_stmt)).scalar_one()
        return [dict(r) for r in rows], total
