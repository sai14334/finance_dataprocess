from datetime import date


def login(client, username, password):
    response = client.post("/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_invalid_amount_rejected(client):
    admin_headers = login(client, "admin", "admin123")
    payload = {
        "amount": "-10.00",
        "type": "expense",
        "category": "misc",
        "date": str(date.today()),
        "notes": "Invalid negative",
    }
    response = client.post("/records", json=payload, headers=admin_headers)
    assert response.status_code == 422


def test_invalid_login_rejected(client):
    response = client.post("/auth/login", json={"username": "admin", "password": "wrongpw"})
    assert response.status_code == 401


def test_page_size_limit_enforced(client):
    admin_headers = login(client, "admin", "admin123")
    response = client.get("/records", headers=admin_headers, params={"page_size": 500})
    assert response.status_code == 422
