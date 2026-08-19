import uuid
from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.core.exceptions import NotFoundError
from app.db.session import get_db
from app.models.enums import OrderStatus
from app.repositories.order_repository import OrderRepository
from app.schemas.common import Page, PaginationParams
from app.schemas.order import OrderDetailResponse, OrderListItemResponse

router = APIRouter()


@router.get("", response_model=Page[OrderListItemResponse])
async def list_sales(
    pagination: PaginationParams = Depends(),
    region_id: uuid.UUID | None = None,
    customer_id: uuid.UUID | None = None,
    status: OrderStatus | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> Page:
    repo = OrderRepository(db)
    items, total = await repo.list_filtered(
        offset=pagination.offset,
        limit=pagination.page_size,
        region_id=region_id,
        customer_id=customer_id,
        status=status,
        date_from=date_from,
        date_to=date_to,
    )
    pages = max(1, (total + pagination.page_size - 1) // pagination.page_size)
    return Page(items=items, total=total, page=pagination.page, page_size=pagination.page_size, pages=pages)


@router.get("/{order_id}", response_model=OrderDetailResponse)
async def get_sale(
    order_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> dict:
    repo = OrderRepository(db)
    detail = await repo.get_detail(order_id)
    if detail is None:
        raise NotFoundError("Order not found")
    return detail
