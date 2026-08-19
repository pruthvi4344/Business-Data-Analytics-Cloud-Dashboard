from uuid import UUID

from pydantic import BaseModel

from app.models.enums import CustomerSegment


class CustomerResponse(BaseModel):
    id: UUID
    name: str
    email: str | None
    segment: CustomerSegment
    region_id: UUID
    region_name: str
    is_active: bool

    model_config = {"from_attributes": True}
