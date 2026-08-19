import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.import_batch import ImportBatch
from app.models.validation import ValidationError as ValidationErrorModel
from app.models.validation import ValidationRun


class ValidationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_import_batch(self, batch_id: uuid.UUID) -> ImportBatch | None:
        return await self.db.get(ImportBatch, batch_id)

    async def get_run(self, run_id: uuid.UUID) -> ValidationRun | None:
        return await self.db.get(ValidationRun, run_id)

    async def get_run_by_batch(self, batch_id: uuid.UUID) -> ValidationRun | None:
        result = await self.db.execute(
            select(ValidationRun).where(ValidationRun.import_batch_id == batch_id)
        )
        return result.scalar_one_or_none()

    async def list_errors(
        self, run_id: uuid.UUID, *, offset: int, limit: int
    ) -> tuple[list[ValidationErrorModel], int]:
        stmt = (
            select(ValidationErrorModel)
            .where(ValidationErrorModel.validation_run_id == run_id)
            .order_by(ValidationErrorModel.row_number)
            .offset(offset)
            .limit(limit)
        )
        count_stmt = (
            select(func.count())
            .select_from(ValidationErrorModel)
            .where(ValidationErrorModel.validation_run_id == run_id)
        )
        items = list((await self.db.execute(stmt)).scalars().all())
        total = (await self.db.execute(count_stmt)).scalar_one()
        return items, total

    async def list_recent_runs(self, *, offset: int, limit: int) -> tuple[list[ValidationRun], int]:
        stmt = select(ValidationRun).order_by(ValidationRun.created_at.desc()).offset(offset).limit(limit)
        count_stmt = select(func.count()).select_from(ValidationRun)
        items = list((await self.db.execute(stmt)).scalars().all())
        total = (await self.db.execute(count_stmt)).scalar_one()
        return items, total
