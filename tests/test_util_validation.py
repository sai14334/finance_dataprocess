from app.schemas.auth import LoginResponse
from app.schemas.record import RecordListResponse, RecordResponse
from app.schemas.user import UserResponse


def test_schema_models_accept_valid_payloads(client):
    response = client.post("/auth/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    login_payload = LoginResponse.model_validate(response.json())

    headers = {"Authorization": f"Bearer {login_payload.access_token}"}

    user_list = client.get("/users", headers=headers)
    assert user_list.status_code == 200
    for item in user_list.json():
        UserResponse.model_validate(item)

    records = client.get("/records", headers=headers)
    assert records.status_code == 200
    RecordListResponse.model_validate(records.json())

    if records.json()["data"]:
        RecordResponse.model_validate(records.json()["data"][0])
