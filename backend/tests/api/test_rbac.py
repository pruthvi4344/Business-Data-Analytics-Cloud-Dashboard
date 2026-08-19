import pytest

from app.models.enums import UserRole


@pytest.mark.parametrize(
    "role,expected_status",
    [(UserRole.ADMIN, 200), (UserRole.ANALYST, 403), (UserRole.MANAGER, 403)],
)
async def test_only_admin_can_list_users(client, seed_reference_data, auth_headers, role, expected_status):
    headers = await auth_headers(role)
    resp = await client.get("/users", headers=headers)
    assert resp.status_code == expected_status


@pytest.mark.parametrize(
    "role,expected_status",
    [(UserRole.ADMIN, 201), (UserRole.ANALYST, 201), (UserRole.MANAGER, 403)],
)
async def test_manager_cannot_import_data(client, seed_reference_data, auth_headers, role, expected_status):
    headers = await auth_headers(role)
    csv_body = (
        "order_number,customer_email,product_sku,region_name,order_date,status,quantity,unit_price\n"
    )
    files = {"file": ("empty_header_only.csv", csv_body, "text/csv")}
    resp = await client.post("/imports", headers=headers, files=files)
    assert resp.status_code == expected_status


@pytest.mark.parametrize(
    "role,expected_status",
    [(UserRole.ADMIN, 200), (UserRole.MANAGER, 200), (UserRole.ANALYST, 403)],
)
async def test_analyst_cannot_view_audit_log(client, seed_reference_data, auth_headers, role, expected_status):
    headers = await auth_headers(role)
    resp = await client.get("/audit", headers=headers)
    assert resp.status_code == expected_status


async def test_unauthenticated_request_to_protected_route_is_401(client, seed_reference_data):
    resp = await client.get("/kpis/summary")
    assert resp.status_code == 401


async def test_all_roles_can_view_dashboard_kpis(client, seed_reference_data, auth_headers):
    for role in UserRole:
        headers = await auth_headers(role)
        resp = await client.get("/kpis/summary", headers=headers)
        assert resp.status_code == 200, f"{role} should be able to view KPIs"
