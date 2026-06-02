def test_login_wrong_password(client):
    r = client.post("/api/auth/login", json={"password": "nope"})
    assert r.status_code == 401


def test_login_good_password(client):
    r = client.post("/api/auth/login", json={"password": "test123"})
    assert r.status_code == 200
    assert r.json()["token"]


def test_protected_without_token(client):
    assert client.get("/api/folders").status_code == 401


def test_protected_with_bad_token(client):
    r = client.get("/api/folders", headers={"Authorization": "Bearer garbage"})
    assert r.status_code == 401


def test_protected_with_token(client, auth_headers):
    assert client.get("/api/folders", headers=auth_headers).status_code == 200
