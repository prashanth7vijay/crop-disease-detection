import json

from tests.conftest import TEST_UID


def test_predict_requires_authentication(client):
    response = client.post("/api/predict", json={"imageStoragePath": "uploads/x/y.jpg"})
    assert response.status_code == 401


def test_predict_rejects_missing_image_reference(client, auth_headers):
    response = client.post("/api/predict", headers=auth_headers, json={})
    body = response.get_json()

    assert response.status_code == 422
    assert body["success"] is False
    assert body["error_code"] == "VALIDATION_ERROR"
    assert "details" in body


def test_predict_success_returns_prediction_payload(client, auth_headers, monkeypatch):
    fake_result = {
        "predictionId": "pred_abc123",
        "imageUrl": "https://firebasestorage.googleapis.com/fake.jpg",
        "diseaseName": "Early Blight",
        "cropType": "Tomato",
        "confidence": 0.9421,
        "topPredictions": [
            {"label": "Early Blight", "crop_type": "Tomato", "confidence": 0.9421}
        ],
        "modelVersion": "v0.1.0-placeholder",
        "processingTimeMs": 842.0,
        "createdAt": "2026-07-12T10:15:00+00:00",
        "isPlaceholderModel": True,
    }

    captured_args = {}

    def fake_run_prediction(**kwargs):
        captured_args.update(kwargs)
        return fake_result

    monkeypatch.setattr(
        "services.prediction_service.run_prediction", fake_run_prediction
    )

    response = client.post(
        "/api/predict",
        headers=auth_headers,
        json={"imageStoragePath": "uploads/test_uid_123/img.jpg"},
    )
    body = response.get_json()

    assert response.status_code == 201
    assert body["success"] is True
    assert body["data"]["diseaseName"] == "Early Blight"
    assert body["data"]["confidence"] == 0.9421
    # Confirms the controller correctly forwarded the authenticated user.
    assert captured_args["user"].uid == TEST_UID
    assert captured_args["image_storage_path"] == "uploads/test_uid_123/img.jpg"


def test_predict_propagates_inference_error_as_500(client, auth_headers, monkeypatch):
    from middleware.exceptions import InferenceError

    def fake_run_prediction(**kwargs):
        raise InferenceError("The model failed to process this image.")

    monkeypatch.setattr(
        "services.prediction_service.run_prediction", fake_run_prediction
    )

    response = client.post(
        "/api/predict",
        headers=auth_headers,
        json={"imageStoragePath": "uploads/test_uid_123/img.jpg"},
    )
    body = response.get_json()

    assert response.status_code == 500
    assert body["error_code"] == "INFERENCE_FAILED"