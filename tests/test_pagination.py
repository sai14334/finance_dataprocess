from datetime import date


def login(client, username, password):
    response = client.post("/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_records_pagination(client):
    admin_headers = login(client, "admin", "admin123")

    for idx in range(45):
        payload = {
            "amount": "10.00",
            "type": "income",
            "category": "misc",
            "date": str(date.today()),
            "notes": f"Entry {idx}",
        }
        response = client.post("/records", json=payload, headers=admin_headers)
        assert response.status_code == 201

    page1 = client.get("/records", headers=admin_headers, params={"page": 1, "page_size": 20})
    assert page1.status_code == 200
    assert page1.json()["meta"]["total"] == 45
    assert len(page1.json()["data"]) == 20

    page3 = client.get("/records", headers=admin_headers, params={"page": 3, "page_size": 20})
    assert page3.status_code == 200
    assert page3.json()["meta"]["total"] == 45
    assert len(page3.json()["data"]) == 5

    page4 = client.get("/records", headers=admin_headers, params={"page": 4, "page_size": 20})
    assert page4.status_code == 200
    assert page4.json()["meta"]["total"] == 45
    assert len(page4.json()["data"]) == 0
