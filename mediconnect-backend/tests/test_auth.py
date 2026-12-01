from tests.conftest import auth_headers


def test_register_and_login(client):
    response = client.post("/api/auth/register", json={
        "email": "new@patient.ai", "password": "password123",
        "first_name": "Nouveau", "last_name": "Patient",
    })
    assert response.status_code == 201
    token = response.json()["access_token"]
    assert token

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["role"] == "PATIENT"

    login = client.post("/api/auth/login", data={
        "username": "new@patient.ai", "password": "password123"})
    assert login.status_code == 200


def test_register_duplicate_email(client):
    payload = {"email": "pat@test.ai", "password": "password123",
               "first_name": "A", "last_name": "B"}
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 409


def test_login_wrong_password(client):
    response = client.post("/api/auth/login", data={
        "username": "pat@test.ai", "password": "wrongpass"})
    assert response.status_code == 401


def test_me_unauthenticated(client):
    assert client.get("/api/auth/me").status_code == 401


def test_me_seeded_patient(client, seeded):
    headers = auth_headers(client, "pat@test.ai", "patient123")
    response = client.get("/api/auth/me", headers=headers)
    assert response.json()["profile"]["first_name"] == "Alice"


def test_invalid_email_rejected(client):
    response = client.post("/api/auth/register", json={
        "email": "not-an-email", "password": "password123",
        "first_name": "A", "last_name": "B"})
    assert response.status_code == 422
