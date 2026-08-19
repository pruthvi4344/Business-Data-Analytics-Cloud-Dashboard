from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.models.enums import ImportFormat, ImportStatus


class ImportBatchResponse(BaseModel):
    id: UUID
    source_filename: str
    format: ImportFormat
    status: ImportStatus
    row_count: int | None
    validation_run_id: UUID | None
    created_at: datetime

    model_config = {"from_attributes": True}
