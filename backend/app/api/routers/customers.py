import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.enums import CustomerSegment
from app.repositories.customer_repository import CustomerRepository
from app.schemas.common import Page, PaginationParams
from app.schemas.customer import CustomerResponse

router = APIRouter()


@router.get("", response_model=Page[CustomerResponse])
async def list_customers(
    pagination: PaginationParams = Depends(),
    region_id: uuid.UUID | None = None,
    segment: CustomerSegment | None = None,
    search: str | None = None,
    is_active: bool | None = None,
    db: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> Page:
    repo = CustomerRepository(db)
    items, total = await repo.list_filtered(
        offset=pagination.offset,
        limit=pagination.page_size,
        region_id=str(region_id) if region_id else None,
        segment=segment,
        search=search,
        is_active=is_active,
    )
    region_names = {c.region_id: c.region.name for c in items}
    payload = [
        CustomerResponse(
            id=c.id,
            name=c.name,
            email=c.email,
            segment=c.segment,
            region_id=c.region_id,
            region_name=region_names.get(c.region_id, ""),
            is_active=c.is_active,
        )
        for c in items
    ]
    pages = max(1, (total + pagination.page_size - 1) // pagination.page_size)
    return Page(items=payload, total=total, page=pagination.page, page_size=pagination.page_size, pages=pages)
