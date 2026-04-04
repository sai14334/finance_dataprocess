def login(client, username, password):
    response = client.post("/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_admin_can_manage_users(client):
    admin_headers = login(client, "admin", "admin123")
    create_payload = {
        "username": "analyst1",
        "full_name": "Analyst One",
        "password": "secret123",
        "role": "analyst",
        "is_active": True,
    }
    create_response = client.post("/users", json=create_payload, headers=admin_headers)
    assert create_response.status_code == 201

    list_response = client.get("/users", headers=admin_headers)
    assert list_response.status_code == 200
    usernames = {user["username"] for user in list_response.json()}
    assert "analyst1" in usernames


def test_non_admin_cannot_manage_users(client):
    admin_headers = login(client, "admin", "admin123")
    create_payload = {
        "username": "viewer1",
        "full_name": "Viewer One",
        "password": "secret123",
        "role": "viewer",
        "is_active": True,
    }
    create_response = client.post("/users", json=create_payload, headers=admin_headers)
    assert create_response.status_code == 201

    viewer_headers = login(client, "viewer1", "secret123")
    list_response = client.get("/users", headers=viewer_headers)
    assert list_response.status_code == 403
