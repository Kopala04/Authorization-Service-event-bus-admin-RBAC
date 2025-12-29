def test_logout_revokes_refresh(client):
    client.post("/auth/register", json={"email": "l@t.com", "password": "password123"})
    login = client.post("/auth/login", json={"email": "l@t.com", "password": "password123"}).json()

    refresh = login["refresh_token"]

    out = client.post("/auth/logout", json={"refresh_token": refresh})
    assert out.status_code == 200

    # refresh after logout should fail
    r = client.post("/auth/refresh", json={"refresh_token": refresh})
    assert r.status_code == 401
