from app.schemas.auth import LoginResponse
from app.schemas.user import UserResponse


def test_login_and_me_schema(client):
    response = client.post("/auth/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    login_payload = LoginResponse.model_validate(response.json())

    me_response = client.get("/auth/me", headers={"Authorization": f"Bearer {login_payload.access_token}"})
    assert me_response.status_code == 200
    UserResponse.model_validate(me_response.json())


def test_auth_me_requires_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401
