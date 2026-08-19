from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel

from app.models.enums import OrderStatus


class OrderItemResponse(BaseModel):
    id: UUID
    product_id: UUID
    product_name: str
    quantity: int
    unit_price: Decimal
    line_total: Decimal

    model_config = {"from_attributes": True}


class OrderListItemResponse(BaseModel):
    id: UUID
    order_number: str
    customer_id: UUID
    customer_name: str
    region_id: UUID
    region_name: str
    order_date: date
    status: OrderStatus
    total_amount: Decimal

    model_config = {"from_attributes": True}


class OrderDetailResponse(OrderListItemResponse):
    items: list[OrderItemResponse]
