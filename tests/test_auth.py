from app.core.security import create_access_token, decode_access_token


def test_token_round_trip():
    token = create_access_token(subject="42", role="admin")
    payload = decode_access_token(token)

    assert payload["sub"] == "42"
    assert payload["role"] == "admin"


def test_login_requires_valid_credentials(client):
    response = client.post(
        "/auth/login",
        json={"email": "missing@example.com", "password": "SecurePass123!"},
    )

    assert response.status_code == 401


def test_profile_requires_authentication(client):
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_logout_clears_cookie(client):
    response = client.post("/auth/logout")

    assert response.status_code == 200
    assert "vrms_access" not in response.cookies
