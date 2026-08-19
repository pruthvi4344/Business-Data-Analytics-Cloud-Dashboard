import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_role
from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.common import Page, PaginationParams
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services import user_service

router = APIRouter()


@router.get("", response_model=Page[UserResponse])
async def list_users(
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
    _actor: User = Depends(require_role(UserRole.ADMIN)),
) -> Page:
    items, total = await user_service.list_users(db, pagination.offset, pagination.page_size)
    pages = max(1, (total + pagination.page_size - 1) // pagination.page_size)
    return Page(items=items, total=total, page=pagination.page, page_size=pagination.page_size, pages=pages)


@router.post("", response_model=UserResponse, status_code=201)
async def create_user(
    payload: UserCreate,
    db: AsyncSession = Depends(get_db),
    actor: User = Depends(require_role(UserRole.ADMIN)),
) -> User:
    return await user_service.create_user(db, payload, actor)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: uuid.UUID,
    payload: UserUpdate,
    db: AsyncSession = Depends(get_db),
    actor: User = Depends(require_role(UserRole.ADMIN)),
) -> User:
    return await user_service.update_user(db, user_id, payload, actor)
