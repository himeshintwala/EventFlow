import pytest
from fastapi.testclient import TestClient
from app.main import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(str(tmp_path / "test.sqlite3"), "a-test-secret-at-least-32-characters-long")
    with TestClient(app) as test_client:
        yield test_client


def register(client, email="user@example.com", password="strong-password"):
    return client.post("/api/auth/register", json={"name": "Test User", "email": email, "password": password})


def login(client, email="user@example.com", password="strong-password"):
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": "Bearer " + response.json()["token"]}
