from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class ProductResponse(BaseModel):
    id: UUID
    sku: str
    name: str
    category: str
    unit_price: Decimal
    is_active: bool

    model_config = {"from_attributes": True}
