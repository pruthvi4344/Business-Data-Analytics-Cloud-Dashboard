from datetime import date

from app.models.enums import UserRole
from tests.conftest import make_order


async def test_kpi_summary_reconciles_with_seeded_fixture(client, db_session, seed_reference_data, auth_headers):
    ref = seed_reference_data
    await make_order(
        db_session, customer=ref["customer"], region=ref["region"], product=ref["product"],
        order_number="ORD-SUM-001", order_date=date(2026, 4, 5), quantity=4, unit_price=25,
    )
    await make_order(
        db_session, customer=ref["customer"], region=ref["region"], product=ref["product"],
        order_number="ORD-SUM-002", order_date=date(2026, 4, 10), quantity=2, unit_price=50,
    )

    headers = await auth_headers(UserRole.ANALYST)
    resp = await client.get(
        "/kpis/summary",
        headers=headers,
        params={"date_from": "2026-04-01", "date_to": "2026-04-30"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["revenue"]["value"] == 200.0  # (4*25) + (2*50)
    assert body["orders"]["value"] == 2
    assert body["aov"]["value"] == 100.0


async def test_kpi_summary_metadata_includes_definition_for_drawer(client, seed_reference_data, auth_headers):
    headers = await auth_headers(UserRole.MANAGER)
    resp = await client.get("/kpis/summary", headers=headers)
    body = resp.json()
    for metric in ("revenue", "orders", "aov", "customers", "target_attainment", "revenue_growth", "quality_rate"):
        assert body[metric]["formula"]
        assert body[metric]["definition"]
        assert body[metric]["source_tables"]


async def test_kpi_trends_returns_points_within_range(client, db_session, seed_reference_data, auth_headers):
    ref = seed_reference_data
    await make_order(
        db_session, customer=ref["customer"], region=ref["region"], product=ref["product"],
        order_number="ORD-TREND-001", order_date=date(2026, 5, 5), quantity=1, unit_price=10,
    )
    headers = await auth_headers(UserRole.ADMIN)
    resp = await client.get(
        "/kpis/trends",
        headers=headers,
        params={"date_from": "2026-05-01", "date_to": "2026-05-31", "granularity": "month"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["granularity"] == "month"
    assert sum(p["revenue"] for p in body["points"]) >= 10.0
