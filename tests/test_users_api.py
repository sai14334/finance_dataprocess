from app.schemas.user import UserResponse


def login(client, username, password):
    response = client.post("/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def create_user(client, admin_headers, username, role, is_active=True):
    payload = {
        "username": username,
        "full_name": username.title(),
        "password": "secret123",
        "role": role,
        "is_active": is_active,
    }
    response = client.post("/users", json=payload, headers=admin_headers)
    assert response.status_code == 201
    UserResponse.model_validate(response.json())
    return response.json()


def test_users_list_get_patch_schema(client):
    admin_headers = login(client, "admin", "admin123")
    created = create_user(client, admin_headers, "analyst2", "analyst")

    list_response = client.get("/users", headers=admin_headers)
    assert list_response.status_code == 200
    for item in list_response.json():
        UserResponse.model_validate(item)

    get_response = client.get(f"/users/{created['id']}", headers=admin_headers)
    assert get_response.status_code == 200
    UserResponse.model_validate(get_response.json())

    patch_response = client.patch(
        f"/users/{created['id']}",
        json={"full_name": "Analyst Two", "is_active": False},
        headers=admin_headers,
    )
    assert patch_response.status_code == 200
    UserResponse.model_validate(patch_response.json())


def test_users_not_found(client):
    admin_headers = login(client, "admin", "admin123")
    response = client.get("/users/9999", headers=admin_headers)
    assert response.status_code == 404


def test_users_security_constraints(client):
    response = client.get("/users")
    assert response.status_code == 401

    admin_headers = login(client, "admin", "admin123")
    create_user(client, admin_headers, "viewer1", "viewer")

    viewer_headers = login(client, "viewer1", "secret123")
    response = client.get("/users", headers=viewer_headers)
    assert response.status_code == 403


def test_inactive_user_cannot_login(client):
    admin_headers = login(client, "admin", "admin123")
    create_user(client, admin_headers, "inactive1", "viewer", is_active=False)

    response = client.post("/auth/login", json={"username": "inactive1", "password": "secret123"})
    assert response.status_code == 403
