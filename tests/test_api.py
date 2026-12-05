from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json() == {"status": "ok"}

def test_chat_requires_auth():
    assert client.post("/chat", json={"question": "hi"}).status_code == 401

def test_register_login_chat():
    client.post("/auth/register", json={"email": "a@b.com", "password": "password123"})
    token = client.post("/auth/login", data={"username": "a@b.com", "password": "password123"}).json()["access_token"]
    r = client.post("/chat", json={"question": "hi"}, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200