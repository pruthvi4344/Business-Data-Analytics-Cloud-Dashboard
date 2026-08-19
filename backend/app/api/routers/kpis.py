import uuid
from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.enums import CustomerSegment
from app.schemas.kpi import KPISummaryResponse, KPITrendsResponse
from app.services import kpi_service

router = APIRouter()


@router.get("/summary", response_model=KPISummaryResponse)
async def kpi_summary(
    region_id: uuid.UUID | None = None,
    segment: CustomerSegment | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> KPISummaryResponse:
    return await kpi_service.get_summary(
        db, region_id=region_id, segment=segment, date_from=date_from, date_to=date_to
    )


@router.get("/trends", response_model=KPITrendsResponse)
async def kpi_trends(
    region_id: uuid.UUID | None = None,
    segment: CustomerSegment | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    granularity: str = "month",
    db: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> KPITrendsResponse:
    return await kpi_service.get_trends(
        db,
        region_id=region_id,
        segment=segment,
        date_from=date_from,
        date_to=date_to,
        granularity=granularity,
    )
