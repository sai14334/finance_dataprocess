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


def test_record_crud_and_filters(client):
    admin_headers = login(client, "admin", "admin123")
    create_user(client, admin_headers, "analyst1", "analyst")
    create_user(client, admin_headers, "viewer1", "viewer")

    record_payload = {
        "amount": "2500.00",
        "type": "income",
        "category": "salary",
        "date": str(date.today()),
        "notes": "April salary",
    }
    create_response = client.post("/records", json=record_payload, headers=admin_headers)
    assert create_response.status_code == 201
    record_id = create_response.json()["id"]

    analyst_headers = login(client, "analyst1", "secret123")
    list_response = client.get("/records", headers=analyst_headers)
    assert list_response.status_code == 200
    assert list_response.json()["meta"]["total"] == 1

    filter_response = client.get("/records", headers=analyst_headers, params={"category": "salary"})
    assert filter_response.status_code == 200
    assert filter_response.json()["meta"]["total"] == 1

    update_payload = {"notes": "Updated note"}
    update_response = client.put(f"/records/{record_id}", json=update_payload, headers=admin_headers)
    assert update_response.status_code == 200
    assert update_response.json()["notes"] == "Updated note"

    delete_response = client.delete(f"/records/{record_id}", headers=admin_headers)
    assert delete_response.status_code == 204

    viewer_headers = login(client, "viewer1", "secret123")
    denied_response = client.get("/records", headers=viewer_headers)
    assert denied_response.status_code == 403
