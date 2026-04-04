from datetime import date

from app.schemas.dashboard import DashboardSummary, MonthlyTrend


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


def create_record(client, admin_headers, payload):
    response = client.post("/records", json=payload, headers=admin_headers)
    assert response.status_code == 201


def test_dashboard_summary_trends_schema(client):
    admin_headers = login(client, "admin", "admin123")
    create_user(client, admin_headers, "viewer2", "viewer")

    record_payload = {
        "amount": "42.00",
        "type": "expense",
        "category": "snacks",
        "date": str(date.today()),
        "notes": "Tea",
    }
    create_record(client, admin_headers, record_payload)

    viewer_headers = login(client, "viewer2", "secret123")
    summary = client.get("/dashboard/summary", headers=viewer_headers, params={"recent_limit": 5})
    assert summary.status_code == 200
    DashboardSummary.model_validate(summary.json())

    trends = client.get("/dashboard/trends/monthly", headers=viewer_headers, params={"months": 3})
    assert trends.status_code == 200
    for item in trends.json():
        MonthlyTrend.model_validate(item)


def test_dashboard_security_constraints(client):
    response = client.get("/dashboard/summary")
    assert response.status_code == 401

    response = client.get("/dashboard/trends/monthly")
    assert response.status_code == 401
