from datetime import date
from decimal import Decimal

from app.models.enums import OrderStatus
from app.models.target import Target
from app.repositories.kpi_repository import KPIRepository
from tests.conftest import make_order


async def test_revenue_and_orders_excludes_cancelled_orders(db_session, seed_reference_data):
    ref = seed_reference_data
    await make_order(
        db_session, customer=ref["customer"], region=ref["region"], product=ref["product"],
        order_number="ORD-KPI-001", order_date=date(2026, 1, 10),
        status=OrderStatus.DELIVERED, quantity=2, unit_price=Decimal("50.00"),
    )
    await make_order(
        db_session, customer=ref["customer"], region=ref["region"], product=ref["product"],
        order_number="ORD-KPI-002", order_date=date(2026, 1, 20),
        status=OrderStatus.CONFIRMED, quantity=1, unit_price=Decimal("250.00"),
    )
    await make_order(
        db_session, customer=ref["customer"], region=ref["region"], product=ref["product"],
        order_number="ORD-KPI-003", order_date=date(2026, 1, 15),
        status=OrderStatus.CANCELLED, quantity=5, unit_price=Decimal("1000.00"),
    )

    repo = KPIRepository(db_session)
    revenue, orders = await repo.revenue_and_orders(
        region_id=None, segment=None, date_from=date(2026, 1, 1), date_to=date(2026, 1, 31)
    )

    assert orders == 2
    assert revenue == 350.0  # (2*50) + (1*250); the cancelled 5*1000 order is excluded


async def test_revenue_and_orders_zero_order_guard(db_session, seed_reference_data):
    repo = KPIRepository(db_session)
    revenue, orders = await repo.revenue_and_orders(
        region_id=None, segment=None, date_from=date(2099, 1, 1), date_to=date(2099, 1, 31)
    )
    assert orders == 0
    assert revenue == 0.0


async def test_active_customer_count_is_distinct(db_session, seed_reference_data):
    ref = seed_reference_data
    await make_order(
        db_session, customer=ref["customer"], region=ref["region"], product=ref["product"],
        order_number="ORD-KPI-010", order_date=date(2026, 2, 1),
    )
    await make_order(
        db_session, customer=ref["customer"], region=ref["region"], product=ref["product"],
        order_number="ORD-KPI-011", order_date=date(2026, 2, 5),
    )

    repo = KPIRepository(db_session)
    count = await repo.active_customer_count(
        region_id=None, segment=None, date_from=date(2026, 2, 1), date_to=date(2026, 2, 28)
    )
    assert count == 1  # same customer on both orders — distinct count, not order count


async def test_target_attainment_fixture(db_session, seed_reference_data):
    ref = seed_reference_data
    db_session.add(
        Target(region_id=ref["region"].id, period=date(2026, 3, 1), target_revenue=Decimal("700"))
    )
    await db_session.commit()

    await make_order(
        db_session, customer=ref["customer"], region=ref["region"], product=ref["product"],
        order_number="ORD-KPI-020", order_date=date(2026, 3, 10),
        quantity=7, unit_price=Decimal("50.00"),  # 350 revenue
    )

    repo = KPIRepository(db_session)
    revenue, _orders = await repo.revenue_and_orders(
        region_id=ref["region"].id, segment=None, date_from=date(2026, 3, 1), date_to=date(2026, 3, 31)
    )
    target = await repo.target_revenue(
        region_id=ref["region"].id, date_from=date(2026, 3, 1), date_to=date(2026, 3, 31)
    )
    attainment = revenue / target * 100
    assert target == 700.0
    assert attainment == 50.0
