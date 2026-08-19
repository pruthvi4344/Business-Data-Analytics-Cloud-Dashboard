from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.session import get_db
from app.repositories.product_repository import ProductRepository
from app.schemas.common import Page, PaginationParams
from app.schemas.product import ProductResponse

router = APIRouter()


@router.get("", response_model=Page[ProductResponse])
async def list_products(
    pagination: PaginationParams = Depends(),
    category: str | None = None,
    search: str | None = None,
    is_active: bool | None = None,
    db: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> Page:
    repo = ProductRepository(db)
    items, total = await repo.list_filtered(
        offset=pagination.offset,
        limit=pagination.page_size,
        category=category,
        search=search,
        is_active=is_active,
    )
    pages = max(1, (total + pagination.page_size - 1) // pagination.page_size)
    return Page(items=items, total=total, page=pagination.page, page_size=pagination.page_size, pages=pages)
