from datetime import datetime, timezone

from tests.conftest import TEST_DISPLAY_NAME, TEST_EMAIL, TEST_UID


def test_profile_requires_authentication(client):
    response = client.get("/api/auth/profile")
    body = response.get_json()

    assert response.status_code == 401
    assert body["success"] is False
    assert body["error_code"] == "AUTH_HEADER_MISSING"


def test_profile_returns_user_data_when_authenticated(client, auth_headers, monkeypatch):
    fake_profile = {
        "uid": TEST_UID,
        "email": TEST_EMAIL,
        "displayName": TEST_DISPLAY_NAME,
        "predictionCount": 3,
        "preferences": {"theme": "dark"},
        "createdAt": datetime.now(timezone.utc),
        "lastLoginAt": datetime.now(timezone.utc),
    }

    monkeypatch.setattr(
        "services.user_service.get_or_create_user_profile",
        lambda user: fake_profile,
    )

    response = client.get("/api/auth/profile", headers=auth_headers)
    body = response.get_json()

    assert response.status_code == 200
    assert body["success"] is True
    assert body["data"]["uid"] == TEST_UID
    assert body["data"]["email"] == TEST_EMAIL
    assert body["data"]["predictionCount"] == 3


def test_profile_rejects_malformed_authorization_header(client):
    response = client.get("/api/auth/profile", headers={"Authorization": "NotBearer sometoken"})
    body = response.get_json()

    assert response.status_code == 401
    assert body["error_code"] == "AUTH_HEADER_MALFORMED"