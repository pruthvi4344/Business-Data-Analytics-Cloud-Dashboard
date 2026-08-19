import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from app.models.enums import OrderStatus, ValidationSeverity
from app.validation.contract import RowError

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MAX_UNIT_PRICE = Decimal("1000000")
MAX_QUANTITY = 100_000
EARLIEST_ORDER_DATE = date(2000, 1, 1)


def _err(row_number, rule_code, message, *, field=None, raw=None, severity=ValidationSeverity.CRITICAL):
    return RowError(
        row_number=row_number,
        rule_code=rule_code,
        severity=severity,
        message=message,
        field=field,
        raw_value=raw,
    )


def validate_row(raw_row: dict[str, str], row_number: int) -> tuple[dict | None, list[RowError]]:
    """Schema + row + business-domain checks (§05 layers 2-4). Referential and duplicate
    checks require database/file-wide context and are performed by the import service."""
    errors: list[RowError] = []
    normalized: dict = {}

    def require(field: str) -> str | None:
        value = (raw_row.get(field) or "").strip()
        if not value:
            errors.append(_err(row_number, "MISSING_REQUIRED_FIELD", f"'{field}' is required", field=field))
            return None
        return value

    order_number = require("order_number")
    if order_number:
        normalized["order_number"] = order_number

    customer_email = require("customer_email")
    if customer_email:
        if not EMAIL_RE.match(customer_email):
            errors.append(
                _err(row_number, "INVALID_FORMAT", "customer_email is not a valid email address",
                     field="customer_email", raw=customer_email)
            )
        else:
            normalized["customer_email"] = customer_email.lower()

    product_sku = require("product_sku")
    if product_sku:
        normalized["product_sku"] = product_sku

    region_name = require("region_name")
    if region_name:
        normalized["region_name"] = region_name

    order_date_raw = require("order_date")
    if order_date_raw:
        try:
            parsed_date = datetime.strptime(order_date_raw, "%Y-%m-%d").date()
        except ValueError:
            errors.append(
                _err(row_number, "INVALID_FORMAT", "order_date must be in YYYY-MM-DD format",
                     field="order_date", raw=order_date_raw)
            )
        else:
            if parsed_date > date.today():
                errors.append(
                    _err(row_number, "FUTURE_DATE", "order_date cannot be in the future",
                         field="order_date", raw=order_date_raw)
                )
            elif parsed_date < EARLIEST_ORDER_DATE:
                errors.append(
                    _err(row_number, "INVALID_RANGE", f"order_date cannot be before {EARLIEST_ORDER_DATE}",
                         field="order_date", raw=order_date_raw)
                )
            else:
                normalized["order_date"] = parsed_date

    status_raw = require("status")
    if status_raw:
        status_upper = status_raw.strip().upper()
        if status_upper not in OrderStatus.__members__:
            errors.append(
                _err(row_number, "INVALID_ENUM_VALUE",
                     f"status must be one of {', '.join(OrderStatus.__members__)}",
                     field="status", raw=status_raw)
            )
        else:
            normalized["status"] = OrderStatus[status_upper]

    quantity_raw = require("quantity")
    if quantity_raw:
        try:
            quantity = int(quantity_raw)
        except ValueError:
            errors.append(
                _err(row_number, "INVALID_TYPE", "quantity must be an integer",
                     field="quantity", raw=quantity_raw)
            )
        else:
            if quantity <= 0:
                errors.append(
                    _err(row_number, "INVALID_RANGE", "quantity must be greater than 0",
                         field="quantity", raw=quantity_raw)
                )
            elif quantity > MAX_QUANTITY:
                errors.append(
                    _err(row_number, "INVALID_RANGE", f"quantity exceeds maximum of {MAX_QUANTITY}",
                         field="quantity", raw=quantity_raw, severity=ValidationSeverity.WARNING)
                )
                normalized["quantity"] = quantity
            else:
                normalized["quantity"] = quantity

    unit_price_raw = require("unit_price")
    if unit_price_raw:
        try:
            unit_price = Decimal(unit_price_raw)
        except InvalidOperation:
            errors.append(
                _err(row_number, "INVALID_TYPE", "unit_price must be a decimal number",
                     field="unit_price", raw=unit_price_raw)
            )
        else:
            if unit_price < 0:
                errors.append(
                    _err(row_number, "INVALID_RANGE", "unit_price cannot be negative",
                         field="unit_price", raw=unit_price_raw)
                )
            elif unit_price > MAX_UNIT_PRICE:
                errors.append(
                    _err(row_number, "INVALID_RANGE", f"unit_price exceeds maximum of {MAX_UNIT_PRICE}",
                         field="unit_price", raw=unit_price_raw, severity=ValidationSeverity.WARNING)
                )
                normalized["unit_price"] = unit_price
            else:
                normalized["unit_price"] = unit_price

    has_critical = any(e.severity == ValidationSeverity.CRITICAL for e in errors)
    if has_critical:
        return None, errors
    return normalized, errors
