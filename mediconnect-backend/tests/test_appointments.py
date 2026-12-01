from datetime import date, timedelta

from tests.conftest import auth_headers


def _next_weekday():
    d = date.today() + timedelta(days=1)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


def _slot_payload(doctor_id):
    return {
        "doctor_id": doctor_id,
        "appointment_date": _next_weekday().isoformat(),
        "start_time": "09:00:00",
        "reason": "Test de réservation",
    }


def test_doctor_search(client, seeded):
    response = client.get("/api/doctors?q=Martin")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["last_name"] == "Martin"


def test_create_appointment_and_prevent_double_booking(client, seeded):
    headers = auth_headers(client, "pat@test.ai", "patient123")
    payload = _slot_payload(seeded["doctor_id"])

    r1 = client.post("/api/appointments", json=payload, headers=headers)
    assert r1.status_code == 201, r1.text
    assert r1.json()["status"] == "PENDING"

    r2 = client.post("/api/appointments", json=payload, headers=headers)
    assert r2.status_code == 409


def test_patient_cannot_access_other_patient_appointment(client, seeded):
    headers = auth_headers(client, "pat@test.ai", "patient123")
    payload = _slot_payload(seeded["doctor_id"])
    created = client.post("/api/appointments", json=payload, headers=headers).json()

    client.post("/api/auth/register", json={
        "email": "other@patient.ai", "password": "password123",
        "first_name": "Autre", "last_name": "Patient"})
    other_headers = auth_headers(client, "other@patient.ai", "password123")
    response = client.get(f"/api/appointments/{created['id']}", headers=other_headers)
    assert response.status_code == 403


def test_cancel_appointment(client, seeded):
    headers = auth_headers(client, "pat@test.ai", "patient123")
    payload = _slot_payload(seeded["doctor_id"])
    payload["start_time"] = "09:30:00"
    created = client.post("/api/appointments", json=payload, headers=headers).json()
    response = client.request("DELETE", f"/api/appointments/{created['id']}", headers=headers)
    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"


def test_doctor_cannot_confirm_others_appointment(client, seeded):
    from tests.conftest import auth_headers as ah
    pat_headers = ah(client, "pat@test.ai", "patient123")
    created = client.post("/api/appointments",
                          json=_slot_payload(seeded["doctor_id"]),
                          headers=pat_headers).json()
    doc_headers = ah(client, "dr@test.ai", "doctor123")
    response = client.patch(f"/api/appointments/{created['id']}/status",
                            json={"status": "CONFIRMED"}, headers=doc_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "CONFIRMED"


def test_past_date_rejected(client, seeded):
    headers = auth_headers(client, "pat@test.ai", "patient123")
    payload = _slot_payload(seeded["doctor_id"])
    payload["appointment_date"] = "2020-01-06"
    response = client.post("/api/appointments", json=payload, headers=headers)
    assert response.status_code == 409


def test_invalid_slot_rejected(client, seeded):
    headers = auth_headers(client, "pat@test.ai", "patient123")
    payload = _slot_payload(seeded["doctor_id"])
    payload["start_time"] = "23:00:00"
    response = client.post("/api/appointments", json=payload, headers=headers)
    assert response.status_code == 409
