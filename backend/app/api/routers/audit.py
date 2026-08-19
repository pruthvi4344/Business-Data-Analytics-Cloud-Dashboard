from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_role
from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.repositories.audit_repository import AuditRepository
from app.schemas.audit import AuditLogResponse
from app.schemas.common import Page, PaginationParams

router = APIRouter()

# Managers get a restricted, self-scoped view; only admins see the full governance trail.
MANAGER_VISIBLE_PREFIXES = ["import."]


@router.get("", response_model=Page[AuditLogResponse])
async def list_audit_logs(
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
    actor: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> Page:
    repo = AuditRepository(db)
    if actor.role == UserRole.ADMIN:
        items, total = await repo.list_filtered(offset=pagination.offset, limit=pagination.page_size)
    else:
        items, total = await repo.list_filtered(
            offset=pagination.offset,
            limit=pagination.page_size,
            action_prefixes=MANAGER_VISIBLE_PREFIXES,
        )
    pages = max(1, (total + pagination.page_size - 1) // pagination.page_size)
    return Page(items=items, total=total, page=pagination.page, page_size=pagination.page_size, pages=pages)
