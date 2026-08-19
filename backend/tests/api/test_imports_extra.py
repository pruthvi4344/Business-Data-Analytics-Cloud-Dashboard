import json

from app.models.enums import UserRole

CSV_HEADER = "order_number,customer_email,product_sku,region_name,order_date,status,quantity,unit_price"


def _row(order_number, customer_email, product_sku, region_name, order_date, status, qty, price):
    return f"{order_number},{customer_email},{product_sku},{region_name},{order_date},{status},{qty},{price}"


async def test_json_import_accepts_records_list(client, seed_reference_data, auth_headers):
    ref = seed_reference_data
    headers = await auth_headers(UserRole.ANALYST)
    payload = {
        "records": [
            {
                "order_number": "ORD-JSON-001",
                "customer_email": ref["customer"].email,
                "product_sku": ref["product"].sku,
                "region_name": ref["region"].name,
                "order_date": "2026-02-01",
                "status": "CONFIRMED",
                "quantity": 2,
                "unit_price": "12.50",
            }
        ]
    }
    resp = await client.post(
        "/imports",
        headers=headers,
        files={"file": ("orders.json", json.dumps(payload), "application/json")},
    )
    assert resp.status_code == 201
    assert resp.json()["status"] == "COMPLETED"
    assert resp.json()["format"] == "JSON"


async def test_json_import_rejects_non_list_payload(client, seed_reference_data, auth_headers):
    headers = await auth_headers(UserRole.ANALYST)
    resp = await client.post(
        "/imports",
        headers=headers,
        files={"file": ("bad.json", json.dumps({"not": "a list"}), "application/json")},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == "FAILED"
    errors = await client.get(
        "/validation/errors", headers=headers, params={"run_id": body["validation_run_id"]}
    )
    assert errors.json()["items"][0]["rule_code"] == "FILE_TYPE_INVALID"


async def test_malformed_json_is_rejected(client, seed_reference_data, auth_headers):
    headers = await auth_headers(UserRole.ANALYST)
    resp = await client.post(
        "/imports",
        headers=headers,
        files={"file": ("broken.json", "{not valid json", "application/json")},
    )
    assert resp.status_code == 201
    assert resp.json()["status"] == "FAILED"


async def test_duplicate_line_within_same_file_is_flagged(client, seed_reference_data, auth_headers):
    ref = seed_reference_data
    headers = await auth_headers(UserRole.ADMIN)
    row = _row(
        "ORD-DUPFILE-001", ref["customer"].email, ref["product"].sku, ref["region"].name,
        "2026-02-05", "CONFIRMED", 1, "10.00",
    )
    csv_body = "\n".join([CSV_HEADER, row, row]) + "\n"

    resp = await client.post(
        "/imports", headers=headers, files={"file": ("dupline.csv", csv_body, "text/csv")}
    )
    body = resp.json()
    errors = await client.get(
        "/validation/errors", headers=headers, params={"run_id": body["validation_run_id"]}
    )
    codes = [e["rule_code"] for e in errors.json()["items"]]
    assert "DUPLICATE_IN_FILE" in codes


async def test_inconsistent_order_header_fields_are_warned_but_accepted(
    client, db_session, seed_reference_data, auth_headers
):
    from app.models.product import Product

    ref = seed_reference_data
    second_product = Product(sku="SKU-SECOND-1", name="Second Product", category="Analytics", unit_price=5)
    db_session.add(second_product)
    await db_session.commit()

    headers = await auth_headers(UserRole.ADMIN)
    # Same order_number, two DIFFERENT product lines (so this isn't an in-file duplicate),
    # but the header fields (order_date/status) disagree between the two lines.
    row1 = _row(
        "ORD-INCONSISTENT-001", ref["customer"].email, ref["product"].sku, ref["region"].name,
        "2026-02-06", "CONFIRMED", 1, "10.00",
    )
    row2 = _row(
        "ORD-INCONSISTENT-001", ref["customer"].email, second_product.sku, ref["region"].name,
        "2026-02-07", "SHIPPED", 1, "10.00",
    )
    csv_body = "\n".join([CSV_HEADER, row1, row2]) + "\n"

    resp = await client.post(
        "/imports", headers=headers, files={"file": ("inconsistent.csv", csv_body, "text/csv")}
    )
    body = resp.json()
    assert body["status"] == "COMPLETED"

    run = await client.get(f"/validation/runs/{body['validation_run_id']}", headers=headers)
    assert run.json()["status"] == "PASSED_WITH_WARNINGS"
    assert run.json()["accepted_records"] == 2
    assert run.json()["warning_count"] >= 2

    errors = await client.get(
        "/validation/errors", headers=headers, params={"run_id": body["validation_run_id"]}
    )
    codes = [e["rule_code"] for e in errors.json()["items"]]
    assert "INCONSISTENT_ORDER_FIELDS" in codes


async def test_empty_uploaded_file_is_rejected(client, seed_reference_data, auth_headers):
    headers = await auth_headers(UserRole.ADMIN)
    resp = await client.post(
        "/imports", headers=headers, files={"file": ("empty.csv", "", "text/csv")}
    )
    assert resp.status_code == 400
    assert resp.json()["error"]["code"] == "empty_file"


async def test_get_import_batch_by_id(client, seed_reference_data, auth_headers):
    ref = seed_reference_data
    headers = await auth_headers(UserRole.ADMIN)
    row = _row(
        "ORD-GETBATCH-001", ref["customer"].email, ref["product"].sku, ref["region"].name,
        "2026-02-08", "CONFIRMED", 1, "10.00",
    )
    csv_body = "\n".join([CSV_HEADER, row]) + "\n"
    created = await client.post(
        "/imports", headers=headers, files={"file": ("getbatch.csv", csv_body, "text/csv")}
    )
    batch_id = created.json()["id"]

    fetched = await client.get(f"/imports/{batch_id}", headers=headers)
    assert fetched.status_code == 200
    assert fetched.json()["id"] == batch_id


async def test_get_unknown_import_batch_returns_404(client, seed_reference_data, auth_headers):
    import uuid

    headers = await auth_headers(UserRole.ADMIN)
    resp = await client.get(f"/imports/{uuid.uuid4()}", headers=headers)
    assert resp.status_code == 404
