def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}

def test_chat_requires_auth(client):
    assert client.post("/chat", json={"question": "hi"}).status_code == 401

def test_register_duplicate_email(client):
    creds = {"email": "x@y.com", "password": "password123"}
    assert client.post("/auth/register", json=creds).status_code == 201
    assert client.post("/auth/register", json=creds).status_code == 400

def test_short_password_rejected(client):
    r = client.post("/auth/register", json={"email": "x@y.com", "password": "short"})
    assert r.status_code == 422

def test_login_wrong_password(client):
    client.post("/auth/register", json={"email": "x@y.com", "password": "password123"})
    r = client.post("/auth/login", data={"username": "x@y.com", "password": "wrongpass"})
    assert r.status_code == 401

def test_chat_with_token(client, auth_headers):
    r = client.post("/chat", json={"question": "hi"}, headers=auth_headers)
    assert r.status_code == 200
    assert "hi" in r.json()["answer"]

def test_upload_rejects_non_pdf(client, auth_headers):
    r = client.post("/upload", files={"file": ("notes.txt", b"hello", "text/plain")}, headers=auth_headers)
    assert r.status_code == 400

def test_upload_pdf(client, auth_headers):
    r = client.post("/upload", files={"file": ("a.pdf", b"%PDF-1.4 fake", "application/pdf")}, headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["filename"] == "a.pdf"