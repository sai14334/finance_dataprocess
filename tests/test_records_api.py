from datetime import date

from app.schemas.record import RecordListResponse, RecordResponse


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
    RecordResponse.model_validate(response.json())
    return response.json()


def test_records_crud_and_list_schema(client):
    admin_headers = login(client, "admin", "admin123")
    create_user(client, admin_headers, "analyst1", "analyst")

    record_payload = {
        "amount": "2500.00",
        "type": "income",
        "category": "salary",
        "date": str(date.today()),
        "notes": "April salary",
    }
    created = create_record(client, admin_headers, record_payload)

    list_response = client.get("/records", headers=admin_headers)
    assert list_response.status_code == 200
    RecordListResponse.model_validate(list_response.json())

    get_response = client.get(f"/records/{created['id']}", headers=admin_headers)
    assert get_response.status_code == 200
    RecordResponse.model_validate(get_response.json())

    update_response = client.put(
        f"/records/{created['id']}",
        json={"notes": "Updated note"},
        headers=admin_headers,
    )
    assert update_response.status_code == 200
    RecordResponse.model_validate(update_response.json())

    delete_response = client.delete(f"/records/{created['id']}", headers=admin_headers)
    assert delete_response.status_code == 204


def test_records_not_found(client):
    admin_headers = login(client, "admin", "admin123")
    response = client.get("/records/9999", headers=admin_headers)
    assert response.status_code == 404


def test_records_security_constraints(client):
    response = client.get("/records")
    assert response.status_code == 401

    admin_headers = login(client, "admin", "admin123")
    create_user(client, admin_headers, "analyst2", "analyst")
    create_user(client, admin_headers, "viewer1", "viewer")

    analyst_headers = login(client, "analyst2", "secret123")
    viewer_headers = login(client, "viewer1", "secret123")

    payload = {
        "amount": "75.00",
        "type": "expense",
        "category": "travel",
        "date": str(date.today()),
        "notes": "Taxi",
    }

    denied_create = client.post("/records", json=payload, headers=analyst_headers)
    assert denied_create.status_code == 403

    denied_list = client.get("/records", headers=viewer_headers)
    assert denied_list.status_code == 403

    created = create_record(client, admin_headers, payload)
    record_id = created["id"]

    denied_update = client.put(
        f"/records/{record_id}",
        json={"notes": "Updated"},
        headers=analyst_headers,
    )
    assert denied_update.status_code == 403

    denied_delete = client.delete(f"/records/{record_id}", headers=analyst_headers)
    assert denied_delete.status_code == 403


def test_records_delete_not_found(client):
    admin_headers = login(client, "admin", "admin123")
    response = client.delete("/records/9999", headers=admin_headers)
    assert response.status_code == 404
