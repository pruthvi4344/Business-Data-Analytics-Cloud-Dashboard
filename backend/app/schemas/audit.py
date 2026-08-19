from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class AuditLogResponse(BaseModel):
    id: UUID
    actor_user_id: UUID | None
    actor_email: str | None
    action: str
    target_type: str | None
    target_id: str | None
    context: dict | None
    created_at: datetime

    model_config = {"from_attributes": True}
