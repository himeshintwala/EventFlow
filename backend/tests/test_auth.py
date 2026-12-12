from conftest import register, login


def test_register_and_login(client):
    response = register(client)
    assert response.status_code == 201
    assert response.json()["role"] == "USER"
    assert "password" not in response.json() and "passwordHash" not in response.json()
    assert login(client)["Authorization"].startswith("Bearer ")


def test_duplicate_email(client):
    assert register(client).status_code == 201
    assert register(client, "USER@example.com").status_code == 409


def test_wrong_password(client):
    register(client)
    assert client.post("/api/auth/login", json={"email": "user@example.com", "password": "wrong"}).status_code == 401


def test_registration_rejects_role_elevation_and_invalid_email(client):
    for extra in [{"role": "ADMIN"}, {"email": "invalid"}, {"password": "short"}]:
        data = {"name": "Test", "email": "test@example.com", "password": "strong-password", **extra}
        assert client.post("/api/auth/register", json=data).status_code == 422
