from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.models.enums import ValidationRunStatus, ValidationSeverity


class ValidationRunResponse(BaseModel):
    id: UUID
    import_batch_id: UUID
    status: ValidationRunStatus
    total_records: int
    accepted_records: int
    rejected_records: int
    warning_count: int
    duplicate_count: int
    missing_field_count: int
    business_rule_failures: int
    quality_rate: float | None
    started_at: datetime | None
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class ValidationErrorResponse(BaseModel):
    id: UUID
    row_number: int
    field: str | None
    rule_code: str
    severity: ValidationSeverity
    message: str
    raw_value: str | None
    normalized_value: str | None

    model_config = {"from_attributes": True}
