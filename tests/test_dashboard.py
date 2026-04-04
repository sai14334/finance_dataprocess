from datetime import date


def login(client, username, password):
    response = client.post("/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def create_user(client, admin_headers, username, role):
    payload = {
        "username": username,
        "full_name": username.title(),
        "password": "secret123",
        "role": role,
        "is_active": True,
    }
    response = client.post("/users", json=payload, headers=admin_headers)
    assert response.status_code == 201


def test_dashboard_summary_access(client):
    admin_headers = login(client, "admin", "admin123")
    create_user(client, admin_headers, "viewer1", "viewer")

    record_payload = {
        "amount": "120.00",
        "type": "expense",
        "category": "utilities",
        "date": str(date.today()),
        "notes": "Electricity bill",
    }
    create_response = client.post("/records", json=record_payload, headers=admin_headers)
    assert create_response.status_code == 201

    viewer_headers = login(client, "viewer1", "secret123")
    summary_response = client.get("/dashboard/summary", headers=viewer_headers)
    assert summary_response.status_code == 200
    assert summary_response.json()["total_expenses"] == "120.00"

    trends_response = client.get("/dashboard/trends/monthly", headers=viewer_headers)
    assert trends_response.status_code == 200
