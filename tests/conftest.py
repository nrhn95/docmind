import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool
from app.db import get_db
from app.main import app

@pytest.fixture
def client(monkeypatch, tmp_path):
    test_engine = create_async_engine(
        "sqlite+aiosqlite://",
        poolclass=StaticPool,
        connect_args={"check_same_thread": False},
    )
    TestSession = async_sessionmaker(test_engine, expire_on_commit=False)

    async def override_get_db():
        async with TestSession() as session:
            yield session

    monkeypatch.setattr("app.main.engine", test_engine)   # lifespan creates tables here
    monkeypatch.setattr("app.main.UPLOAD_DIR", tmp_path)  # uploads go to a temp folder
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

@pytest.fixture
def auth_headers(client):
    creds = {"email": "a@b.com", "password": "password123"}
    client.post("/auth/register", json=creds)
    r = client.post("/auth/login", data={"username": creds["email"], "password": creds["password"]})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}