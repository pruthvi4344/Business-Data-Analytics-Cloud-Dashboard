import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.core.exceptions import NotFoundError
from app.db.session import get_db
from app.repositories.validation_repository import ValidationRepository
from app.schemas.common import Page, PaginationParams
from app.schemas.validation import ValidationErrorResponse, ValidationRunResponse

router = APIRouter()


def _to_run_response(run) -> ValidationRunResponse:
    quality_rate = (
        (run.accepted_records / run.total_records * 100) if run.total_records else None
    )
    return ValidationRunResponse(
        id=run.id,
        import_batch_id=run.import_batch_id,
        status=run.status,
        total_records=run.total_records,
        accepted_records=run.accepted_records,
        rejected_records=run.rejected_records,
        warning_count=run.warning_count,
        duplicate_count=run.duplicate_count,
        missing_field_count=run.missing_field_count,
        business_rule_failures=run.business_rule_failures,
        quality_rate=quality_rate,
        started_at=run.started_at,
        completed_at=run.completed_at,
    )


@router.get("/runs", response_model=Page[ValidationRunResponse])
async def list_runs(
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> Page:
    repo = ValidationRepository(db)
    items, total = await repo.list_recent_runs(offset=pagination.offset, limit=pagination.page_size)
    pages = max(1, (total + pagination.page_size - 1) // pagination.page_size)
    return Page(
        items=[_to_run_response(r) for r in items],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        pages=pages,
    )


@router.get("/runs/{run_id}", response_model=ValidationRunResponse)
async def get_run(
    run_id: uuid.UUID, db: AsyncSession = Depends(get_db), _user=Depends(get_current_user)
) -> ValidationRunResponse:
    run = await ValidationRepository(db).get_run(run_id)
    if run is None:
        raise NotFoundError("Validation run not found")
    return _to_run_response(run)


@router.get("/errors", response_model=Page[ValidationErrorResponse])
async def list_errors(
    run_id: uuid.UUID,
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> Page:
    repo = ValidationRepository(db)
    run = await repo.get_run(run_id)
    if run is None:
        raise NotFoundError("Validation run not found")
    items, total = await repo.list_errors(run_id, offset=pagination.offset, limit=pagination.page_size)
    pages = max(1, (total + pagination.page_size - 1) // pagination.page_size)
    return Page(items=items, total=total, page=pagination.page, page_size=pagination.page_size, pages=pages)
