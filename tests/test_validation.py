from datetime import date, timedelta


def login(client, username, password):
    response = client.post("/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_invalid_role_rejected(client):
    admin_headers = login(client, "admin", "admin123")
    payload = {
        "username": "badrole",
        "full_name": "Bad Role",
        "password": "secret123",
        "role": "superuser",
        "is_active": True,
    }
    response = client.post("/users", json=payload, headers=admin_headers)
    assert response.status_code == 422


def test_missing_record_fields(client):
    admin_headers = login(client, "admin", "admin123")
    payload = {
        "type": "income",
        "category": "salary",
        "date": str(date.today()),
    }
    response = client.post("/records", json=payload, headers=admin_headers)
    assert response.status_code == 422


def test_bad_date_range_validation(client):
    admin_headers = login(client, "admin", "admin123")
    start_date = date.today()
    end_date = start_date - timedelta(days=7)
    response = client.get(
        "/records",
        headers=admin_headers,
        params={"start_date": str(start_date), "end_date": str(end_date)},
    )
    assert response.status_code == 422
