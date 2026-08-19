"""All models must be imported here so Alembic autogenerate and Base.metadata see them."""

from app.models.audit_log import AuditLog
from app.models.customer import Customer
from app.models.import_batch import ImportBatch
from app.models.kpi_snapshot import KPISnapshot
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.region import Region
from app.models.target import Target
from app.models.user import User
from app.models.validation import ValidationError, ValidationRun

__all__ = [
    "AuditLog",
    "Customer",
    "ImportBatch",
    "KPISnapshot",
    "Order",
    "OrderItem",
    "Product",
    "Region",
    "Target",
    "User",
    "ValidationError",
    "ValidationRun",
]
