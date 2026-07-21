from typing import Any, Dict, Generator

import pytest

from app import create_app
from config import TestingConfig

TEST_UID = "test_uid_123"
TEST_EMAIL = "farmer@example.com"
TEST_DISPLAY_NAME = "Test Farmer"


@pytest.fixture()
def app():
    flask_app = create_app(TestingConfig)
    flask_app.config.update({"TESTING": True})
    yield flask_app


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def mock_verified_token(monkeypatch) -> Dict[str, Any]:
    
    fake_decoded_token = {
        "uid": TEST_UID,
        "email": TEST_EMAIL,
        "name": TEST_DISPLAY_NAME,
        "email_verified": True,
    }

    def _fake_verify_token(id_token: str) -> Dict[str, Any]:
        return fake_decoded_token

    monkeypatch.setattr(
        "middleware.auth_middleware._verify_token", _fake_verify_token
    )
    return fake_decoded_token


@pytest.fixture()
def auth_headers(mock_verified_token) -> Dict[str, str]:
    
    return {"Authorization": "Bearer fake-test-token"}