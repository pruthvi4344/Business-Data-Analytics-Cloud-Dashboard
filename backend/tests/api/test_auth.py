from app.models.enums import UserRole


async def test_login_with_valid_credentials_succeeds(client, seed_reference_data):
    user = seed_reference_data["users"][UserRole.ADMIN]
    resp = await client.post("/auth/login", json={"email": user.email, "password": "TestPass123!"})
    assert resp.status_code == 200
    body = resp.json()
    assert "access_token" in body
    assert "refresh_token" in body
    assert body["token_type"] == "bearer"


async def test_login_with_wrong_password_returns_401(client, seed_reference_data):
    user = seed_reference_data["users"][UserRole.ADMIN]
    resp = await client.post("/auth/login", json={"email": user.email, "password": "wrong-password"})
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "authentication_failed"


async def test_login_with_unknown_email_returns_401(client, seed_reference_data):
    resp = await client.post(
        "/auth/login", json={"email": "nobody@nowhere.example", "password": "whatever"}
    )
    assert resp.status_code == 401


async def test_me_requires_bearer_token(client, seed_reference_data):
    resp = await client.get("/auth/me")
    assert resp.status_code == 401


async def test_me_returns_current_user(client, seed_reference_data, auth_headers):
    headers = await auth_headers(UserRole.ANALYST)
    resp = await client.get("/auth/me", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["role"] == "ANALYST"


async def test_refresh_issues_new_token_pair(client, seed_reference_data):
    user = seed_reference_data["users"][UserRole.ADMIN]
    login = await client.post("/auth/login", json={"email": user.email, "password": "TestPass123!"})
    refresh_token = login.json()["refresh_token"]

    resp = await client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


async def test_refresh_rejects_access_token_used_as_refresh(client, seed_reference_data):
    user = seed_reference_data["users"][UserRole.ADMIN]
    login = await client.post("/auth/login", json={"email": user.email, "password": "TestPass123!"})
    access_token = login.json()["access_token"]

    resp = await client.post("/auth/refresh", json={"refresh_token": access_token})
    assert resp.status_code == 401


async def test_logout_requires_auth_and_succeeds(client, seed_reference_data, auth_headers):
    headers = await auth_headers(UserRole.ADMIN)
    resp = await client.post("/auth/logout", headers=headers)
    assert resp.status_code == 204
