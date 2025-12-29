def test_register_and_login(client):
    r = client.post("/auth/register", json={"email": "a@b.com", "password": "password123"})
    assert r.status_code == 200

    r = client.post("/auth/login", json={"email": "a@b.com", "password": "password123"})
    assert r.status_code == 200
    data = r.json()
    assert "access_token" in data
    assert "refresh_token" in data

def test_login_wrong_password(client):
    client.post("/auth/register", json={"email": "x@y.com", "password": "password123"})
    r = client.post("/auth/login", json={"email": "x@y.com", "password": "wrong"})
    assert r.status_code == 401
