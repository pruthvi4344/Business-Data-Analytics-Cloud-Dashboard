from app.models.enums import UserRole


async def test_admin_can_create_user(client, seed_reference_data, auth_headers):
    headers = await auth_headers(UserRole.ADMIN)
    resp = await client.post(
        "/users",
        headers=headers,
        json={
            "email": "new.analyst@test.example",
            "password": "SecurePass123!",
            "full_name": "New Analyst",
            "role": "ANALYST",
        },
    )
    assert resp.status_code == 201
    assert resp.json()["email"] == "new.analyst@test.example"


async def test_creating_duplicate_email_returns_409(client, seed_reference_data, auth_headers):
    headers = await auth_headers(UserRole.ADMIN)
    existing_email = seed_reference_data["users"][UserRole.ANALYST].email
    resp = await client.post(
        "/users",
        headers=headers,
        json={
            "email": existing_email,
            "password": "SecurePass123!",
            "full_name": "Duplicate",
            "role": "ANALYST",
        },
    )
    assert resp.status_code == 409


async def test_admin_can_change_user_role_and_it_is_audited(client, seed_reference_data, auth_headers):
    headers = await auth_headers(UserRole.ADMIN)
    target = seed_reference_data["users"][UserRole.ANALYST]

    resp = await client.patch(f"/users/{target.id}", headers=headers, json={"role": "MANAGER"})
    assert resp.status_code == 200
    assert resp.json()["role"] == "MANAGER"

    audit = await client.get("/audit", headers=headers, params={"page_size": 50})
    actions = [a["action"] for a in audit.json()["items"]]
    assert "user.updated" in actions


async def test_deactivating_user_is_reflected_immediately(client, seed_reference_data, auth_headers):
    headers = await auth_headers(UserRole.ADMIN)
    target = seed_reference_data["users"][UserRole.MANAGER]

    resp = await client.patch(f"/users/{target.id}", headers=headers, json={"is_active": False})
    assert resp.status_code == 200
    assert resp.json()["is_active"] is False
