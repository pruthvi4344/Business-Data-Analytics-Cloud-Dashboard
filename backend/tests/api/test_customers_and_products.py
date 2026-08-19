from app.models.customer import Customer
from app.models.enums import CustomerSegment, UserRole
from app.models.product import Product


async def test_customer_list_filters_by_segment_and_search(client, db_session, seed_reference_data, auth_headers):
    ref = seed_reference_data
    db_session.add(
        Customer(
            name="Zephyr Industrial",
            email="ops@zephyr.example",
            segment=CustomerSegment.ENTERPRISE,
            region_id=ref["region"].id,
            is_active=True,
        )
    )
    await db_session.commit()

    headers = await auth_headers(UserRole.ANALYST)
    resp = await client.get("/customers", headers=headers, params={"segment": "ENTERPRISE"})
    assert resp.status_code == 200
    names = [c["name"] for c in resp.json()["items"]]
    assert "Zephyr Industrial" in names

    resp2 = await client.get("/customers", headers=headers, params={"search": "zephyr"})
    assert any(c["name"] == "Zephyr Industrial" for c in resp2.json()["items"])

    resp3 = await client.get("/customers", headers=headers, params={"is_active": "true"})
    assert resp3.status_code == 200


async def test_product_list_filters_by_category_and_search(client, db_session, seed_reference_data, auth_headers):
    db_session.add(
        Product(sku="SKU-EXTRA-1", name="Vector Search Add-on", category="Analytics", unit_price=42, is_active=True)
    )
    await db_session.commit()

    headers = await auth_headers(UserRole.MANAGER)
    resp = await client.get("/products", headers=headers, params={"category": "Analytics"})
    assert resp.status_code == 200
    skus = [p["sku"] for p in resp.json()["items"]]
    assert "SKU-EXTRA-1" in skus

    resp2 = await client.get("/products", headers=headers, params={"search": "vector"})
    assert any(p["sku"] == "SKU-EXTRA-1" for p in resp2.json()["items"])
