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


@pytest.fixture
def user(client):
    register(client)
    return login(client)


@pytest.fixture
def admin(client):
    from app.auth import add_user
    add_user(client.app.state.database_path, 'Admin', 'admin@example.com', 'strong-password', 'ADMIN')
    return login(client, 'admin@example.com')


def event_data(**changes):
    from datetime import datetime, timedelta, timezone
    return {'code': 'EV-001', 'name': 'Developer Summit', 'venue': 'Ahmedabad',
            'category': 'conference', 'startsAt': (datetime.now(timezone.utc) + timedelta(days=5)).isoformat(),
            'ticketPrice': 199.50, 'seatsAvailable': 10, **changes}


def create_event(client, admin, **changes):
    response = client.post('/api/events', headers=admin, json=event_data(**changes))
    assert response.status_code == 201, response.text
    return response.json()
