from datetime import date, timedelta

from app.models.enums import OrderStatus, ValidationSeverity
from app.validation.rules import validate_row


def valid_row(**overrides) -> dict:
    row = {
        "order_number": "ORD-000001",
        "customer_email": "buyer@example.com",
        "product_sku": "SKU-1",
        "region_name": "North America",
        "order_date": "2026-01-15",
        "status": "CONFIRMED",
        "quantity": "3",
        "unit_price": "19.99",
    }
    row.update(overrides)
    return row


def test_valid_row_normalizes_cleanly():
    normalized, errors = validate_row(valid_row(), 1)
    assert errors == []
    assert normalized["order_number"] == "ORD-000001"
    assert normalized["customer_email"] == "buyer@example.com"
    assert normalized["order_date"] == date(2026, 1, 15)
    assert normalized["status"] == OrderStatus.CONFIRMED
    assert normalized["quantity"] == 3
    assert str(normalized["unit_price"]) == "19.99"


def test_missing_required_field_is_critical_and_rejects_row():
    normalized, errors = validate_row(valid_row(customer_email=""), 2)
    assert normalized is None
    assert any(e.rule_code == "MISSING_REQUIRED_FIELD" and e.field == "customer_email" for e in errors)
    assert all(e.severity == ValidationSeverity.CRITICAL for e in errors)


def test_invalid_email_format_rejected():
    normalized, errors = validate_row(valid_row(customer_email="not-an-email"), 3)
    assert normalized is None
    assert any(e.rule_code == "INVALID_FORMAT" and e.field == "customer_email" for e in errors)


def test_future_order_date_rejected():
    future = (date.today() + timedelta(days=5)).isoformat()
    normalized, errors = validate_row(valid_row(order_date=future), 4)
    assert normalized is None
    assert any(e.rule_code == "FUTURE_DATE" for e in errors)


def test_malformed_date_rejected():
    normalized, errors = validate_row(valid_row(order_date="15/01/2026"), 5)
    assert normalized is None
    assert any(e.rule_code == "INVALID_FORMAT" and e.field == "order_date" for e in errors)


def test_invalid_status_enum_rejected():
    normalized, errors = validate_row(valid_row(status="SHIPPPED"), 6)
    assert normalized is None
    assert any(e.rule_code == "INVALID_ENUM_VALUE" and e.field == "status" for e in errors)


def test_non_positive_quantity_rejected():
    normalized, errors = validate_row(valid_row(quantity="0"), 7)
    assert normalized is None
    assert any(e.rule_code == "INVALID_RANGE" and e.field == "quantity" for e in errors)


def test_non_integer_quantity_rejected():
    normalized, errors = validate_row(valid_row(quantity="three"), 8)
    assert normalized is None
    assert any(e.rule_code == "INVALID_TYPE" and e.field == "quantity" for e in errors)


def test_negative_unit_price_rejected():
    normalized, errors = validate_row(valid_row(unit_price="-5.00"), 9)
    assert normalized is None
    assert any(e.rule_code == "INVALID_RANGE" and e.field == "unit_price" for e in errors)


def test_non_numeric_unit_price_rejected():
    normalized, errors = validate_row(valid_row(unit_price="free"), 10)
    assert normalized is None
    assert any(e.rule_code == "INVALID_TYPE" and e.field == "unit_price" for e in errors)


def test_excessive_quantity_is_a_warning_not_a_rejection():
    normalized, errors = validate_row(valid_row(quantity="200000"), 11)
    assert normalized is not None
    assert normalized["quantity"] == 200000
    assert any(e.rule_code == "INVALID_RANGE" and e.severity == ValidationSeverity.WARNING for e in errors)


def test_multiple_missing_fields_all_reported():
    normalized, errors = validate_row(valid_row(order_number="", product_sku="", region_name=""), 12)
    assert normalized is None
    missing_fields = {e.field for e in errors if e.rule_code == "MISSING_REQUIRED_FIELD"}
    assert missing_fields == {"order_number", "product_sku", "region_name"}
