from models.user import AuthenticatedUser
from services import prediction_service

FAKE_USER = AuthenticatedUser(uid="uid_123", email="farmer@example.com", display_name="Farmer")


def _patch_happy_path(monkeypatch, inference_result=None):
    monkeypatch.setattr("services.prediction_service.user_service.get_or_create_user_profile", lambda user: {})
    monkeypatch.setattr("services.prediction_service.download_image_bytes", lambda **k: b"fake-image-bytes")
    monkeypatch.setattr("services.prediction_service.validate_file_size", lambda *a, **k: None)
    monkeypatch.setattr("services.prediction_service.validate_and_open_image", lambda *a, **k: "FAKE_PIL_IMAGE")

    default_result = {
        "disease_name": "Early Blight",
        "crop_type": "Tomato",
        "confidence": 0.95,
        "top_predictions": [{"label": "Early Blight", "crop_type": "Tomato", "confidence": 0.95}],
        "processing_time_ms": 123.4,
        "is_placeholder_model": True,
    }
    monkeypatch.setattr(
        "services.prediction_service.run_inference",
        lambda *a, **k: inference_result or default_result,
    )

    created = {}
    monkeypatch.setattr(
        "services.prediction_service.create_document",
        lambda collection, doc_id, data: created.update({"collection": collection, "doc_id": doc_id, "data": data}),
    )

    incremented = {"called": False}
    monkeypatch.setattr(
        "services.prediction_service.user_service.increment_prediction_count",
        lambda uid: incremented.__setitem__("called", True),
    )

    return created, incremented


def test_run_prediction_happy_path_persists_and_returns_result(monkeypatch):
    created, incremented = _patch_happy_path(monkeypatch)

    result = prediction_service.run_prediction(
        user=FAKE_USER,
        image_storage_path="uploads/uid_123/img.jpg",
        image_url=None,
        max_upload_size_mb=10,
        allowed_extensions=["jpg", "jpeg", "png"],
        model_input_size=224,
        model_version="v0.1.0-placeholder",
    )

    assert result["diseaseName"] == "Early Blight"
    assert result["cropType"] == "Tomato"
    assert result["confidence"] == 0.95
    assert result["isPlaceholderModel"] is True

    assert created["collection"] == "prediction_history"
    assert created["data"]["uid"] == "uid_123"
    assert created["data"]["diseaseName"] == "Early Blight"
    assert incremented["called"] is True


def test_run_prediction_propagates_storage_download_failure(monkeypatch):
    from utils.storage_downloader import StorageDownloadError

    monkeypatch.setattr("services.prediction_service.user_service.get_or_create_user_profile", lambda user: {})

    def fake_download(**kwargs):
        raise StorageDownloadError("Failed to download the image from Firebase Storage.")

    monkeypatch.setattr("services.prediction_service.download_image_bytes", fake_download)

    import pytest

    with pytest.raises(StorageDownloadError):
        prediction_service.run_prediction(
            user=FAKE_USER,
            image_storage_path="uploads/uid_123/missing.jpg",
            image_url=None,
            max_upload_size_mb=10,
            allowed_extensions=["jpg", "jpeg", "png"],
            model_input_size=224,
            model_version="v0.1.0-placeholder",
        )


def test_run_prediction_propagates_inference_failure(monkeypatch):
    from middleware.exceptions import InferenceError

    monkeypatch.setattr("services.prediction_service.user_service.get_or_create_user_profile", lambda user: {})
    monkeypatch.setattr("services.prediction_service.download_image_bytes", lambda **k: b"fake-bytes")
    monkeypatch.setattr("services.prediction_service.validate_file_size", lambda *a, **k: None)
    monkeypatch.setattr("services.prediction_service.validate_and_open_image", lambda *a, **k: "FAKE_PIL_IMAGE")

    def fake_run_inference(*a, **k):
        raise InferenceError("The model failed to process this image.")

    monkeypatch.setattr("services.prediction_service.run_inference", fake_run_inference)

    import pytest

    with pytest.raises(InferenceError):
        prediction_service.run_prediction(
            user=FAKE_USER,
            image_storage_path="uploads/uid_123/img.jpg",
            image_url=None,
            max_upload_size_mb=10,
            allowed_extensions=["jpg", "jpeg", "png"],
            model_input_size=224,
            model_version="v0.1.0-placeholder",
        )