from datetime import timedelta
from main import create_access_token


def register(client):
    return client.post("/register", json={
        "username": "alice",
        "email": "alice@example.com",
        "password": "secret123",
    })


def login(client, password):
    return client.post("/login", data={
        "username": "alice@example.com",
        "password": password,
    })


def test_login_with_correct_password(client):
    register(client)
    response = login(client, "secret123")
    assert response.status_code == 200

    token = response.json()["access_token"]
    profile = client.get("/profile", headers={"Authorization": f"Bearer {token}"})
    assert profile.status_code == 200
    assert profile.json()["username"] == "alice"


def test_login_with_wrong_password(client):
    register(client)
    response = login(client, "wrong")
    assert response.status_code == 400
    assert "access_token" not in response.json()


def test_expired_token_is_refused(client):
    user_id = register(client).json()["id"]
    token = create_access_token({"sub": str(user_id)}, timedelta(minutes=-1))
    response = client.get("/profile", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_login_with_unknown_email(client):
    response = login(client, "secret123")
    assert response.status_code == 400
    assert "access_token" not in response.json()
