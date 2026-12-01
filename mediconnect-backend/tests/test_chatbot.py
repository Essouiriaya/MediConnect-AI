from tests.conftest import auth_headers


def test_chatbot_fallback_when_ai_disabled(client, seeded):
    headers = auth_headers(client, "pat@test.ai", "patient123")
    response = client.post("/api/chatbot/ask", json={"message": "Bonjour"}, headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert "momentanément indisponible" in body["answer"]
    assert body["session_id"]


def test_chatbot_session_persistence(client, seeded):
    headers = auth_headers(client, "pat@test.ai", "patient123")
    r1 = client.post("/api/chatbot/ask", json={"message": "Bonjour"}, headers=headers)
    session_id = r1.json()["session_id"]
    sessions = client.get("/api/chatbot/sessions", headers=headers).json()
    assert any(s["id"] == session_id for s in sessions)
    messages = client.get(f"/api/chatbot/sessions/{session_id}/messages", headers=headers)
    assert len(messages.json()) == 2  # user + assistant


def test_chatbot_requires_auth(client):
    assert client.post("/api/chatbot/ask", json={"message": "Bonjour"}).status_code == 401
