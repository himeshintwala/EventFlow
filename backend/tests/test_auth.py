
from datetime import datetime, timedelta, timezone

import jwt
from conftest import register


def test_register_and_login(client):
    response = register(client)
    assert response.status_code == 201
    assert response.json()["role"] == "USER"
    assert set(response.json()) == {"id", "name", "email", "role"}

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "user@example.com",
            "password": "strong-password",
        },
    )
    assert login_response.status_code == 200
    assert set(login_response.json()["user"]) == {
        "id", "name", "email", "role"
    }
    assert login_response.json()["token"]


def test_duplicate_email(client):
    assert register(client).status_code == 201
    assert register(client, "USER@example.com").status_code == 409


def test_wrong_password(client):
    register(client)
    assert client.post(
        "/api/auth/login",
        json={"email": "user@example.com", "password": "wrong"},
    ).status_code == 401


def test_registration_rejects_role_elevation_and_invalid_email(client):
    for extra in [
        {"role": "ADMIN"},
        {"email": "invalid"},
        {"password": "short"},
    ]:
        data = {
            "name": "Test",
            "email": "test@example.com",
            "password": "strong-password",
            **extra,
        }
        assert client.post("/api/auth/register", json=data).status_code == 422


def test_expired_token_is_rejected(client):
    user = register(client).json()
    token = jwt.encode(
        {
            "sub": str(user["id"]),
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
        },
        client.app.state.secret,
        algorithm="HS256",
    )
    response = client.get(
        "/api/bookings/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401
