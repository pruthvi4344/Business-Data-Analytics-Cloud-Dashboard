import hashlib
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AppError, ConflictError
from app.models.customer import Customer
from app.models.enums import ImportFormat, ImportStatus, ValidationRunStatus, ValidationSeverity
from app.models.import_batch import ImportBatch
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.region import Region
from app.models.user import User
from app.models.validation import ValidationError as ValidationErrorModel
from app.models.validation import ValidationRun
from app.services.audit_service import record_audit_event
from app.validation.contract import RowError
from app.validation.parsers import FileParseError, parse_upload
from app.validation.rules import validate_row

DUPLICATE_RULE_CODES = {"DUPLICATE_IN_FILE", "DUPLICATE_ORDER_NUMBER"}
BUSINESS_RULE_CODES = {
    "FUTURE_DATE",
    "INVALID_RANGE",
    "INVALID_ENUM_VALUE",
    "INVALID_FORMAT",
    "INVALID_TYPE",
    "UNKNOWN_CUSTOMER",
    "UNKNOWN_PRODUCT",
    "UNKNOWN_REGION",
    "INCONSISTENT_ORDER_FIELDS",
}


async def _reject_whole_file(
    db: AsyncSession, *, filename: str, checksum: str, fmt: ImportFormat, uploader: User, error: FileParseError
) -> ImportBatch:
    now = datetime.now(UTC)
    batch = ImportBatch(
        source_filename=filename,
        checksum=checksum,
        source="upload",
        format=fmt,
        uploaded_by=uploader.id,
        status=ImportStatus.FAILED,
        row_count=0,
    )
    db.add(batch)
    await db.flush()

    run = ValidationRun(
        import_batch_id=batch.id,
        status=ValidationRunStatus.FAILED,
        total_records=0,
        accepted_records=0,
        rejected_records=0,
        warning_count=0,
        duplicate_count=0,
        missing_field_count=0,
        business_rule_failures=0,
        started_at=now,
        completed_at=now,
    )
    db.add(run)
    await db.flush()

    db.add(
        ValidationErrorModel(
            validation_run_id=run.id,
            row_number=0,
            field=None,
            rule_code=error.rule_code,
            severity=ValidationSeverity.CRITICAL,
            message=error.message,
        )
    )
    await record_audit_event(
        db,
        actor_user_id=uploader.id,
        action="import.rejected",
        target_type="import_batch",
        target_id=str(batch.id),
        context={"reason": error.rule_code},
    )
    await db.commit()
    await db.refresh(batch)
    return batch


def _detect_duplicates_in_file(normalized_rows: dict[int, dict]) -> dict[int, list[RowError]]:
    errors: dict[int, list[RowError]] = {}
    seen: dict[tuple[str, str], int] = {}
    for row_number, data in normalized_rows.items():
        key_order = data.get("order_number")
        key_sku = data.get("product_sku")
        if not key_order or not key_sku:
            continue
        key = (key_order, key_sku)
        if key in seen:
            errors.setdefault(row_number, []).append(
                RowError(
                    row_number=row_number,
                    rule_code="DUPLICATE_IN_FILE",
                    severity=ValidationSeverity.CRITICAL,
                    message=f"Duplicate order line for order {key_order} / product {key_sku} in this file",
                )
            )
        else:
            seen[key] = row_number
    return errors


async def _detect_duplicate_orders_in_db(
    db: AsyncSession, normalized_rows: dict[int, dict]
) -> dict[int, list[RowError]]:
    order_numbers = {d["order_number"] for d in normalized_rows.values() if d.get("order_number")}
    if not order_numbers:
        return {}
    result = await db.execute(select(Order.order_number).where(Order.order_number.in_(order_numbers)))
    existing = set(result.scalars().all())
    if not existing:
        return {}
    errors: dict[int, list[RowError]] = {}
    for row_number, data in normalized_rows.items():
        if data.get("order_number") in existing:
            errors.setdefault(row_number, []).append(
                RowError(
                    row_number=row_number,
                    rule_code="DUPLICATE_ORDER_NUMBER",
                    severity=ValidationSeverity.CRITICAL,
                    message=f"Order {data['order_number']} already exists in the warehouse",
                    field="order_number",
                )
            )
    return errors


def _detect_cross_record_inconsistencies(normalized_rows: dict[int, dict]) -> dict[int, list[RowError]]:
    groups: dict[str, list[int]] = {}
    for row_number, data in normalized_rows.items():
        order_number = data.get("order_number")
        if order_number:
            groups.setdefault(order_number, []).append(row_number)

    errors: dict[int, list[RowError]] = {}
    header_fields = ("customer_email", "region_name", "order_date", "status")
    for order_number, row_numbers in groups.items():
        if len(row_numbers) < 2:
            continue
        first = normalized_rows[row_numbers[0]]
        inconsistent = False
        for rn in row_numbers[1:]:
            other = normalized_rows[rn]
            if any(other.get(f) != first.get(f) for f in header_fields):
                inconsistent = True
                break
        if inconsistent:
            for rn in row_numbers:
                errors.setdefault(rn, []).append(
                    RowError(
                        row_number=rn,
                        rule_code="INCONSISTENT_ORDER_FIELDS",
                        severity=ValidationSeverity.WARNING,
                        message=(
                            f"Rows for order {order_number} disagree on customer/region/date/status; "
                            "the first occurrence was used"
                        ),
                    )
                )
    return errors


async def process_import(
    db: AsyncSession, *, filename: str, content_type: str | None, raw: bytes, uploader: User
) -> ImportBatch:
    settings = get_settings()
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if len(raw) > max_bytes:
        raise AppError(
            f"File exceeds the {settings.max_upload_size_mb}MB upload limit",
            code="file_too_large",
        )
    if not raw:
        raise AppError("Uploaded file is empty", code="empty_file")

    checksum = hashlib.sha256(raw).hexdigest()
    existing = await db.execute(select(ImportBatch).where(ImportBatch.checksum == checksum))
    if existing.scalar_one_or_none() is not None:
        raise ConflictError(
            "This exact file has already been imported (idempotency check on file checksum)"
        )

    try:
        rows, fmt_str = parse_upload(filename, raw)
    except FileParseError as exc:
        fmt_guess = ImportFormat.JSON if filename.lower().endswith(".json") else ImportFormat.CSV
        return await _reject_whole_file(
            db, filename=filename, checksum=checksum, fmt=fmt_guess, uploader=uploader, error=exc
        )

    fmt = ImportFormat(fmt_str)
    now = datetime.now(UTC)

    batch = ImportBatch(
        source_filename=filename,
        checksum=checksum,
        source="upload",
        format=fmt,
        uploaded_by=uploader.id,
        status=ImportStatus.PROCESSING,
        row_count=len(rows),
    )
    db.add(batch)
    await db.flush()

    run = ValidationRun(
        import_batch_id=batch.id, status=ValidationRunStatus.RUNNING, started_at=now
    )
    db.add(run)
    await db.flush()

    all_errors: dict[int, list[RowError]] = {}
    normalized_rows: dict[int, dict] = {}

    for idx, raw_row in enumerate(rows, start=1):
        normalized, errors = validate_row(raw_row, idx)
        if errors:
            all_errors.setdefault(idx, []).extend(errors)
        if normalized is not None:
            normalized_rows[idx] = normalized

    # Referential checks against dimension tables.
    emails = {d["customer_email"] for d in normalized_rows.values() if "customer_email" in d}
    skus = {d["product_sku"] for d in normalized_rows.values() if "product_sku" in d}
    region_names = {d["region_name"] for d in normalized_rows.values() if "region_name" in d}

    customer_map = {}
    if emails:
        customer_result = await db.execute(select(Customer).where(Customer.email.in_(emails)))
        customer_map = {c.email.lower(): c for c in customer_result.scalars().all() if c.email}

    product_map = {}
    if skus:
        product_result = await db.execute(select(Product).where(Product.sku.in_(skus)))
        product_map = {p.sku: p for p in product_result.scalars().all()}

    region_map = {}
    if region_names:
        region_result = await db.execute(select(Region).where(Region.name.in_(region_names)))
        region_map = {r.name: r for r in region_result.scalars().all()}

    for idx, data in list(normalized_rows.items()):
        row_errors = []
        if "customer_email" in data and data["customer_email"] not in customer_map:
            row_errors.append(
                RowError(idx, "UNKNOWN_CUSTOMER", ValidationSeverity.CRITICAL,
                          f"No customer found with email {data['customer_email']}", field="customer_email")
            )
        if "product_sku" in data and data["product_sku"] not in product_map:
            row_errors.append(
                RowError(idx, "UNKNOWN_PRODUCT", ValidationSeverity.CRITICAL,
                          f"No product found with SKU {data['product_sku']}", field="product_sku")
            )
        if "region_name" in data and data["region_name"] not in region_map:
            row_errors.append(
                RowError(idx, "UNKNOWN_REGION", ValidationSeverity.CRITICAL,
                          f"No region found named {data['region_name']}", field="region_name")
            )
        if row_errors:
            all_errors.setdefault(idx, []).extend(row_errors)
            del normalized_rows[idx]

    # Duplicate detection (in-file and against the warehouse).
    for source in (
        _detect_duplicates_in_file(normalized_rows),
        await _detect_duplicate_orders_in_db(db, normalized_rows),
    ):
        for idx, errs in source.items():
            all_errors.setdefault(idx, []).extend(errs)
            normalized_rows.pop(idx, None)

    # Cross-record consistency (warning-level; rows stay accepted).
    for idx, errs in _detect_cross_record_inconsistencies(normalized_rows).items():
        all_errors.setdefault(idx, []).extend(errs)

    # Build warehouse facts from accepted rows, grouped by order_number.
    order_groups: dict[str, list[int]] = {}
    for idx, data in normalized_rows.items():
        order_groups.setdefault(data["order_number"], []).append(idx)

    for order_number, row_numbers in order_groups.items():
        header = normalized_rows[row_numbers[0]]
        order = Order(
            order_number=order_number,
            customer_id=customer_map[header["customer_email"]].id,
            region_id=region_map[header["region_name"]].id,
            order_date=header["order_date"],
            status=header["status"],
            import_batch_id=batch.id,
        )
        db.add(order)
        await db.flush()
        for rn in row_numbers:
            row_data = normalized_rows[rn]
            db.add(
                OrderItem(
                    order_id=order.id,
                    product_id=product_map[row_data["product_sku"]].id,
                    quantity=row_data["quantity"],
                    unit_price=row_data["unit_price"],
                )
            )

    for errs in all_errors.values():
        for e in errs:
            db.add(
                ValidationErrorModel(
                    validation_run_id=run.id,
                    row_number=e.row_number,
                    field=e.field,
                    rule_code=e.rule_code,
                    severity=e.severity,
                    message=e.message,
                    raw_value=e.raw_value,
                    normalized_value=e.normalized_value,
                )
            )

    total_records = len(rows)
    rejected_records = total_records - len(normalized_rows)
    accepted_records = len(normalized_rows)
    all_error_list = [e for errs in all_errors.values() for e in errs]
    warning_count = sum(1 for e in all_error_list if e.severity == ValidationSeverity.WARNING)
    duplicate_count = sum(1 for e in all_error_list if e.rule_code in DUPLICATE_RULE_CODES)
    missing_field_count = sum(1 for e in all_error_list if e.rule_code == "MISSING_REQUIRED_FIELD")
    business_rule_failures = sum(1 for e in all_error_list if e.rule_code in BUSINESS_RULE_CODES)

    if total_records == 0 or accepted_records == 0:
        run_status = ValidationRunStatus.FAILED
        batch_status = ImportStatus.FAILED
    elif rejected_records == 0 and warning_count == 0:
        run_status = ValidationRunStatus.PASSED
        batch_status = ImportStatus.COMPLETED
    else:
        run_status = ValidationRunStatus.PASSED_WITH_WARNINGS
        batch_status = ImportStatus.COMPLETED

    run.status = run_status
    run.total_records = total_records
    run.accepted_records = accepted_records
    run.rejected_records = rejected_records
    run.warning_count = warning_count
    run.duplicate_count = duplicate_count
    run.missing_field_count = missing_field_count
    run.business_rule_failures = business_rule_failures
    run.completed_at = datetime.now(UTC)

    batch.status = batch_status

    await record_audit_event(
        db,
        actor_user_id=uploader.id,
        action="import.processed",
        target_type="import_batch",
        target_id=str(batch.id),
        context={
            "status": batch_status.value,
            "total_records": total_records,
            "accepted_records": accepted_records,
            "rejected_records": rejected_records,
        },
    )

    await db.commit()
    await db.refresh(batch)
    return batch
