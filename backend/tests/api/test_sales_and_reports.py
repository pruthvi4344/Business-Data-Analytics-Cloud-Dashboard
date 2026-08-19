from datetime import date

from app.models.enums import UserRole
from tests.conftest import make_order


async def test_sales_filtering_by_date_range(client, db_session, seed_reference_data, auth_headers):
    ref = seed_reference_data
    await make_order(
        db_session, customer=ref["customer"], region=ref["region"], product=ref["product"],
        order_number="ORD-FILT-IN", order_date=date(2026, 6, 15),
    )
    await make_order(
        db_session, customer=ref["customer"], region=ref["region"], product=ref["product"],
        order_number="ORD-FILT-OUT", order_date=date(2026, 7, 15),
    )

    headers = await auth_headers(UserRole.ANALYST)
    resp = await client.get(
        "/sales", headers=headers, params={"date_from": "2026-06-01", "date_to": "2026-06-30"}
    )
    assert resp.status_code == 200
    numbers = [o["order_number"] for o in resp.json()["items"]]
    assert "ORD-FILT-IN" in numbers
    assert "ORD-FILT-OUT" not in numbers


async def test_sales_no_matching_filter_returns_empty_page(client, seed_reference_data, auth_headers):
    headers = await auth_headers(UserRole.ANALYST)
    resp = await client.get("/sales", headers=headers, params={"date_from": "2099-01-01", "date_to": "2099-01-02"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["items"] == []
    assert body["total"] == 0


async def test_sale_drill_down_returns_line_items(client, db_session, seed_reference_data, auth_headers):
    ref = seed_reference_data
    order = await make_order(
        db_session, customer=ref["customer"], region=ref["region"], product=ref["product"],
        order_number="ORD-DRILL-001", order_date=date(2026, 6, 1), quantity=3, unit_price=15,
    )
    headers = await auth_headers(UserRole.MANAGER)
    resp = await client.get(f"/sales/{order.id}", headers=headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["order_number"] == "ORD-DRILL-001"
    assert len(body["items"]) == 1
    assert body["items"][0]["quantity"] == 3


async def test_sale_drill_down_404_for_unknown_id(client, seed_reference_data, auth_headers):
    import uuid

    headers = await auth_headers(UserRole.MANAGER)
    resp = await client.get(f"/sales/{uuid.uuid4()}", headers=headers)
    assert resp.status_code == 404


async def test_reports_export_returns_csv(client, db_session, seed_reference_data, auth_headers):
    ref = seed_reference_data
    await make_order(
        db_session, customer=ref["customer"], region=ref["region"], product=ref["product"],
        order_number="ORD-EXPORT-001", order_date=date(2026, 6, 2),
    )
    headers = await auth_headers(UserRole.MANAGER)
    resp = await client.get("/reports/export", headers=headers)
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/csv")
    assert "ORD-EXPORT-001" in resp.text
