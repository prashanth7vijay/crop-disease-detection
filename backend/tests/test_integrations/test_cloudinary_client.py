import pytest

from integrations import cloudinary_client
from integrations.cloudinary_client import CloudinaryError


@pytest.fixture(autouse=True)
def reset_cloudinary_configured_state(monkeypatch):
    
    monkeypatch.setattr(cloudinary_client, "_cloudinary_configured", False)


class FakeConfig(dict):
    """A minimal stand-in for Flask's app.config (supports .get())."""


def test_configure_cloudinary_succeeds_with_valid_credentials(monkeypatch):
    captured = {}
    monkeypatch.setattr(
        cloudinary_client.cloudinary,
        "config",
        lambda **kwargs: captured.update(kwargs),
    )

    config = FakeConfig(
        CLOUDINARY_CLOUD_NAME="my-cloud",
        CLOUDINARY_API_KEY="my-key",
        CLOUDINARY_API_SECRET="my-secret",
    )
    cloudinary_client.configure_cloudinary(config)

    assert captured["cloud_name"] == "my-cloud"
    assert captured["api_key"] == "my-key"
    assert captured["api_secret"] == "my-secret"
    assert captured["secure"] is True
    assert cloudinary_client.is_configured() is True


def test_configure_cloudinary_is_idempotent(monkeypatch):
    call_count = {"n": 0}
    monkeypatch.setattr(
        cloudinary_client.cloudinary,
        "config",
        lambda **kwargs: call_count.__setitem__("n", call_count["n"] + 1),
    )

    config = FakeConfig(
        CLOUDINARY_CLOUD_NAME="my-cloud",
        CLOUDINARY_API_KEY="my-key",
        CLOUDINARY_API_SECRET="my-secret",
    )
    cloudinary_client.configure_cloudinary(config)
    cloudinary_client.configure_cloudinary(config)
    cloudinary_client.configure_cloudinary(config)

    assert call_count["n"] == 1


@pytest.mark.parametrize(
    "config",
    [
        FakeConfig(CLOUDINARY_CLOUD_NAME="", CLOUDINARY_API_KEY="k", CLOUDINARY_API_SECRET="s"),
        FakeConfig(CLOUDINARY_CLOUD_NAME="c", CLOUDINARY_API_KEY="", CLOUDINARY_API_SECRET="s"),
        FakeConfig(CLOUDINARY_CLOUD_NAME="c", CLOUDINARY_API_KEY="k", CLOUDINARY_API_SECRET=""),
        FakeConfig(),
    ],
)
def test_configure_cloudinary_raises_when_credentials_missing(config):
    with pytest.raises(ValueError, match="not fully configured"):
        cloudinary_client.configure_cloudinary(config)
    assert cloudinary_client.is_configured() is False


def test_delete_image_success(monkeypatch):
    monkeypatch.setattr(
        cloudinary_client.cloudinary.uploader,
        "destroy",
        lambda public_id: {"result": "ok"},
    )
    # Should not raise.
    cloudinary_client.delete_image("uploads/uid123/photo_abc")


def test_delete_image_not_found_is_not_an_error(monkeypatch):
    """Deleting an already-absent asset must be treated as success, not failure."""
    monkeypatch.setattr(
        cloudinary_client.cloudinary.uploader,
        "destroy",
        lambda public_id: {"result": "not found"},
    )
    # Should not raise.
    cloudinary_client.delete_image("uploads/uid123/already_gone")


def test_delete_image_raises_cloudinary_error_on_sdk_failure(monkeypatch):
    def fake_destroy(public_id):
        raise RuntimeError("network timeout")

    monkeypatch.setattr(cloudinary_client.cloudinary.uploader, "destroy", fake_destroy)

    with pytest.raises(CloudinaryError, match="Failed to delete image"):
        cloudinary_client.delete_image("uploads/uid123/photo_abc")


def test_delete_image_with_empty_public_id_is_a_noop(monkeypatch):
    destroy_called = {"called": False}
    monkeypatch.setattr(
        cloudinary_client.cloudinary.uploader,
        "destroy",
        lambda public_id: destroy_called.__setitem__("called", True),
    )

    cloudinary_client.delete_image("")

    assert destroy_called["called"] is False


def test_delete_image_logs_warning_on_unexpected_response(monkeypatch, caplog):
    monkeypatch.setattr(
        cloudinary_client.cloudinary.uploader,
        "destroy",
        lambda public_id: {"result": "rate_limited"},
    )
    cloudinary_client.delete_image("uploads/uid123/photo_abc")