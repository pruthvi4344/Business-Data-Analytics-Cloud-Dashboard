from app.models.enums import UserRole


def _csv(rows: list[str]) -> str:
    header = "order_number,customer_email,product_sku,region_name,order_date,status,quantity,unit_price"
    return "\n".join([header, *rows]) + "\n"


async def test_valid_import_is_accepted_and_creates_orders(client, seed_reference_data, auth_headers):
    ref = seed_reference_data
    headers = await auth_headers(UserRole.ADMIN)
    csv_body = _csv(
        [f"ORD-API-001,{ref['customer'].email},{ref['product'].sku},{ref['region'].name},2026-01-10,CONFIRMED,2,25.00"]
    )
    resp = await client.post(
        "/imports", headers=headers, files={"file": ("valid.csv", csv_body, "text/csv")}
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == "COMPLETED"
    assert body["row_count"] == 1

    run = await client.get(f"/validation/runs/{body['validation_run_id']}", headers=headers)
    assert run.status_code == 200
    assert run.json()["accepted_records"] == 1
    assert run.json()["rejected_records"] == 0

    sale = await client.get("/sales", headers=headers, params={"page_size": 5})
    numbers = [s["order_number"] for s in sale.json()["items"]]
    assert "ORD-API-001" in numbers


async def test_invalid_rows_are_explainable_via_validation_errors(client, seed_reference_data, auth_headers):
    ref = seed_reference_data
    headers = await auth_headers(UserRole.ADMIN)
    csv_body = _csv(
        [
            f"ORD-API-010,unknown@nowhere.example,{ref['product'].sku},{ref['region'].name},2026-01-10,CONFIRMED,2,25.00",
        ]
    )
    resp = await client.post(
        "/imports", headers=headers, files={"file": ("invalid.csv", csv_body, "text/csv")}
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == "FAILED"

    errors = await client.get(
        "/validation/errors", headers=headers, params={"run_id": body["validation_run_id"]}
    )
    assert errors.status_code == 200
    items = errors.json()["items"]
    assert len(items) == 1
    assert items[0]["rule_code"] == "UNKNOWN_CUSTOMER"
    assert items[0]["row_number"] == 1


async def test_reuploading_identical_file_is_rejected_as_conflict(client, seed_reference_data, auth_headers):
    ref = seed_reference_data
    headers = await auth_headers(UserRole.ADMIN)
    csv_body = _csv(
        [f"ORD-API-020,{ref['customer'].email},{ref['product'].sku},{ref['region'].name},2026-01-10,CONFIRMED,2,25.00"]
    )
    first = await client.post(
        "/imports", headers=headers, files={"file": ("dup.csv", csv_body, "text/csv")}
    )
    assert first.status_code == 201

    second = await client.post(
        "/imports", headers=headers, files={"file": ("dup.csv", csv_body, "text/csv")}
    )
    assert second.status_code == 409


async def test_duplicate_order_number_across_files_is_flagged(client, seed_reference_data, auth_headers):
    ref = seed_reference_data
    headers = await auth_headers(UserRole.ADMIN)
    first_csv = _csv(
        [f"ORD-API-030,{ref['customer'].email},{ref['product'].sku},{ref['region'].name},2026-01-10,CONFIRMED,2,25.00"]
    )
    first = await client.post(
        "/imports", headers=headers, files={"file": ("first.csv", first_csv, "text/csv")}
    )
    assert first.json()["status"] == "COMPLETED"

    second_csv = _csv(
        [f"ORD-API-030,{ref['customer'].email},{ref['product'].sku},{ref['region'].name},2026-01-11,CONFIRMED,1,99.00"]
    )
    second = await client.post(
        "/imports", headers=headers, files={"file": ("second.csv", second_csv, "text/csv")}
    )
    assert second.status_code == 201
    body = second.json()
    assert body["status"] == "FAILED"

    errors = await client.get(
        "/validation/errors", headers=headers, params={"run_id": body["validation_run_id"]}
    )
    assert errors.json()["items"][0]["rule_code"] == "DUPLICATE_ORDER_NUMBER"


async def test_missing_required_column_rejects_whole_file(client, seed_reference_data, auth_headers):
    headers = await auth_headers(UserRole.ADMIN)
    csv_body = "order_number,customer_email\nORD-1,x@example.com\n"
    resp = await client.post(
        "/imports", headers=headers, files={"file": ("bad_header.csv", csv_body, "text/csv")}
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == "FAILED"
    assert body["row_count"] == 0

    errors = await client.get(
        "/validation/errors", headers=headers, params={"run_id": body["validation_run_id"]}
    )
    assert errors.json()["items"][0]["rule_code"] == "MISSING_REQUIRED_COLUMN"


async def test_unsupported_file_type_is_rejected(client, seed_reference_data, auth_headers):
    headers = await auth_headers(UserRole.ADMIN)
    resp = await client.post(
        "/imports", headers=headers, files={"file": ("data.txt", "hello", "text/plain")}
    )
    assert resp.status_code == 201
    assert resp.json()["status"] == "FAILED"


async def test_oversized_file_is_rejected(client, seed_reference_data, auth_headers, monkeypatch):
    from app.core import config

    monkeypatch.setenv("MAX_UPLOAD_SIZE_MB", "0")
    config.get_settings.cache_clear()
    try:
        headers = await auth_headers(UserRole.ADMIN)
        csv_body = _csv(["ORD-1,a@example.com,SKU-1,North,2026-01-01,CONFIRMED,1,1.00"])
        resp = await client.post(
            "/imports", headers=headers, files={"file": ("big.csv", csv_body, "text/csv")}
        )
        assert resp.status_code == 400
        assert resp.json()["error"]["code"] == "file_too_large"
    finally:
        config.get_settings.cache_clear()
