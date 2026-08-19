import uuid

from fastapi import APIRouter, Depends, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_role
from app.core.exceptions import NotFoundError
from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.repositories.validation_repository import ValidationRepository
from app.schemas.import_batch import ImportBatchResponse
from app.services import import_service

router = APIRouter()


@router.post("", response_model=ImportBatchResponse, status_code=201)
async def create_import(
    file: UploadFile,
    db: AsyncSession = Depends(get_db),
    uploader: User = Depends(require_role(UserRole.ADMIN, UserRole.ANALYST)),
) -> ImportBatchResponse:
    raw = await file.read()
    batch = await import_service.process_import(
        db,
        filename=file.filename or "upload",
        content_type=file.content_type,
        raw=raw,
        uploader=uploader,
    )
    run = await ValidationRepository(db).get_run_by_batch(batch.id)
    return ImportBatchResponse(
        id=batch.id,
        source_filename=batch.source_filename,
        format=batch.format,
        status=batch.status,
        row_count=batch.row_count,
        validation_run_id=run.id if run else None,
        created_at=batch.created_at,
    )


@router.get("/{batch_id}", response_model=ImportBatchResponse)
async def get_import(
    batch_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(require_role(UserRole.ADMIN, UserRole.ANALYST, UserRole.MANAGER)),
) -> ImportBatchResponse:
    repo = ValidationRepository(db)
    batch = await repo.get_import_batch(batch_id)
    if batch is None:
        raise NotFoundError("Import batch not found")
    run = await repo.get_run_by_batch(batch_id)
    return ImportBatchResponse(
        id=batch.id,
        source_filename=batch.source_filename,
        format=batch.format,
        status=batch.status,
        row_count=batch.row_count,
        validation_run_id=run.id if run else None,
        created_at=batch.created_at,
    )
