from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.models.enums import OrderStatus
from app.models.order import Order, OrderItem
from app.models.target import Target
from tests.conftest import make_order


async def test_order_number_uniqueness_is_enforced(db_session, seed_reference_data):
    ref = seed_reference_data
    await make_order(
        db_session,
        customer=ref["customer"],
        region=ref["region"],
        product=ref["product"],
        order_number="ORD-DUP-001",
        order_date=date(2026, 1, 1),
    )

    dup = Order(
        order_number="ORD-DUP-001",
        customer_id=ref["customer"].id,
        region_id=ref["region"].id,
        order_date=date(2026, 1, 2),
        status=OrderStatus.CONFIRMED,
    )
    db_session.add(dup)
    with pytest.raises(IntegrityError):
        await db_session.flush()


async def test_order_item_quantity_must_be_positive(db_session, seed_reference_data):
    ref = seed_reference_data
    order = Order(
        order_number="ORD-NEG-QTY",
        customer_id=ref["customer"].id,
        region_id=ref["region"].id,
        order_date=date(2026, 1, 1),
        status=OrderStatus.CONFIRMED,
    )
    db_session.add(order)
    await db_session.flush()

    db_session.add(
        OrderItem(order_id=order.id, product_id=ref["product"].id, quantity=0, unit_price=Decimal("10.00"))
    )
    with pytest.raises(IntegrityError):
        await db_session.flush()


async def test_target_region_period_uniqueness_is_enforced(db_session, seed_reference_data):
    region = seed_reference_data["region"]
    period = date(2026, 1, 1)
    db_session.add(Target(region_id=region.id, period=period, target_revenue=Decimal("100000")))
    await db_session.flush()

    db_session.add(Target(region_id=region.id, period=period, target_revenue=Decimal("200000")))
    with pytest.raises(IntegrityError):
        await db_session.flush()


async def test_import_batch_checksum_uniqueness_is_enforced(db_session):
    # Create a user inline to own the import batches (keeps this test self-contained).
    from app.core.security import hash_password
    from app.models.enums import ImportFormat, ImportStatus, UserRole
    from app.models.import_batch import ImportBatch
    from app.models.user import User

    user = User(
        email="importer@test.example",
        password_hash=hash_password("x"),
        full_name="Importer",
        role=UserRole.ADMIN,
    )
    db_session.add(user)
    await db_session.flush()

    batch1 = ImportBatch(
        source_filename="a.csv",
        checksum="same-checksum",
        source="upload",
        format=ImportFormat.CSV,
        uploaded_by=user.id,
        status=ImportStatus.COMPLETED,
    )
    db_session.add(batch1)
    await db_session.flush()

    batch2 = ImportBatch(
        source_filename="b.csv",
        checksum="same-checksum",
        source="upload",
        format=ImportFormat.CSV,
        uploaded_by=user.id,
        status=ImportStatus.COMPLETED,
    )
    db_session.add(batch2)
    with pytest.raises(IntegrityError):
        await db_session.flush()
