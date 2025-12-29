def test_refresh_rotation(client):
    client.post("/auth/register", json={"email": "r@t.com", "password": "password123"})
    login = client.post("/auth/login", json={"email": "r@t.com", "password": "password123"}).json()

    old_refresh = login["refresh_token"]

    refreshed = client.post("/auth/refresh", json={"refresh_token": old_refresh})
    assert refreshed.status_code == 200
    new_pair = refreshed.json()
    assert new_pair["refresh_token"] != old_refresh

    # reuse old refresh should fail (rotation)
    reused = client.post("/auth/refresh", json={"refresh_token": old_refresh})
    assert reused.status_code == 401
