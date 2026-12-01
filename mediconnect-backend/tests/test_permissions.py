from tests.conftest import auth_headers


def test_patient_cannot_access_admin_dashboard(client, seeded):
    headers = auth_headers(client, "pat@test.ai", "patient123")
    response = client.get("/api/admin/dashboard", headers=headers)
    assert response.status_code == 403


def test_admin_dashboard_ok(client, seeded):
    headers = auth_headers(client, "admin@test.ai", "admin123")
    response = client.get("/api/admin/dashboard", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert "total_patients" in body and "appointments_by_day" in body


def test_notifications_authenticated_only(client, seeded):
    headers = auth_headers(client, "pat@test.ai", "patient123")
    assert client.get("/api/notifications", headers=headers).status_code == 200
    assert client.get("/api/notifications").status_code == 401
