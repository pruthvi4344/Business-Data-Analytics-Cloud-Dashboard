async def test_health_returns_ok_without_auth(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


async def test_ready_confirms_database_connectivity(client):
    resp = await client.get("/ready")
    assert resp.status_code == 200
    assert resp.json()["database"] == "connected"
