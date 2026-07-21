import pytest

from middleware.exceptions import ForbiddenError, NotFoundError
from services import history_service

OWNER_UID = "owner_uid"
OTHER_UID = "other_uid"
PREDICTION_ID = "pred_xyz"


def _fake_prediction_doc(uid: str) -> dict:
    return {
        "_id": PREDICTION_ID,
        "predictionId": PREDICTION_ID,
        "uid": uid,
        "userEmail": "owner@example.com",
        "imageUrl": "https://example.com/img.jpg",
        "imageStoragePath": "uploads/owner_uid/photo_abc123",
        "diseaseName": "Early Blight",
        "cropType": "Tomato",
        "confidence": 0.9,
        "topPredictions": [],
        "modelVersion": "v0.1.0-placeholder",
        "processingTimeMs": 100.0,
        "createdAt": None,
    }


def test_get_prediction_detail_raises_not_found_when_missing(monkeypatch):
    monkeypatch.setattr("services.history_service.get_document", lambda *a, **k: None)

    with pytest.raises(NotFoundError):
        history_service.get_prediction_detail(uid=OWNER_UID, prediction_id=PREDICTION_ID)


def test_get_prediction_detail_raises_forbidden_for_other_users_record(monkeypatch):
    monkeypatch.setattr(
        "services.history_service.get_document",
        lambda *a, **k: _fake_prediction_doc(uid=OTHER_UID),
    )

    with pytest.raises(ForbiddenError):
        history_service.get_prediction_detail(uid=OWNER_UID, prediction_id=PREDICTION_ID)


def test_get_prediction_detail_succeeds_for_owner(monkeypatch):
    monkeypatch.setattr(
        "services.history_service.get_document",
        lambda *a, **k: _fake_prediction_doc(uid=OWNER_UID),
    )

    result = history_service.get_prediction_detail(uid=OWNER_UID, prediction_id=PREDICTION_ID)
    assert result["predictionId"] == PREDICTION_ID
    assert result["diseaseName"] == "Early Blight"


def test_delete_prediction_cleans_up_storage_and_firestore_and_counter(monkeypatch):
    monkeypatch.setattr(
        "services.history_service.get_document",
        lambda *a, **k: _fake_prediction_doc(uid=OWNER_UID),
    )

    deleted_public_ids = []
    monkeypatch.setattr(
        "services.history_service.delete_image",
        lambda public_id: deleted_public_ids.append(public_id),
    )

    deleted_docs = []
    monkeypatch.setattr(
        "services.history_service.delete_document",
        lambda collection, doc_id: deleted_docs.append((collection, doc_id)),
    )

    decremented = {"called_with": None}
    monkeypatch.setattr(
        "services.history_service.user_service.decrement_prediction_count",
        lambda uid: decremented.__setitem__("called_with", uid),
    )

    history_service.delete_prediction(uid=OWNER_UID, prediction_id=PREDICTION_ID)

    assert deleted_public_ids == ["uploads/owner_uid/photo_abc123"]
    assert deleted_docs == [("prediction_history", PREDICTION_ID)]
    assert decremented["called_with"] == OWNER_UID


def test_delete_prediction_raises_forbidden_for_other_users_record(monkeypatch):
    monkeypatch.setattr(
        "services.history_service.get_document",
        lambda *a, **k: _fake_prediction_doc(uid=OTHER_UID),
    )

    with pytest.raises(ForbiddenError):
        history_service.delete_prediction(uid=OWNER_UID, prediction_id=PREDICTION_ID)