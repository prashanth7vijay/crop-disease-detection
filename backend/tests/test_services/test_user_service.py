from models.user import AuthenticatedUser
from services import user_service

FAKE_UID = "uid_abc"


def test_get_or_create_user_profile_creates_new_profile_when_missing(monkeypatch):
    created = {}

    monkeypatch.setattr("services.user_service.get_document", lambda *a, **k: None)

    def fake_create_document(collection, document_id, data):
        created["collection"] = collection
        created["document_id"] = document_id
        created["data"] = data

    monkeypatch.setattr("services.user_service.create_document", fake_create_document)

    user = AuthenticatedUser(uid=FAKE_UID, email="a@b.com", display_name="A B")
    profile = user_service.get_or_create_user_profile(user)

    assert created["document_id"] == FAKE_UID
    assert created["data"]["email"] == "a@b.com"
    assert created["data"]["predictionCount"] == 0
    assert created["data"]["preferences"] == {"theme": "light"}
    assert profile["uid"] == FAKE_UID


def test_get_or_create_user_profile_updates_last_login_when_existing(monkeypatch):
    existing_profile = {
        "uid": FAKE_UID,
        "email": "a@b.com",
        "displayName": "A B",
        "predictionCount": 7,
        "preferences": {"theme": "dark"},
    }

    monkeypatch.setattr("services.user_service.get_document", lambda *a, **k: dict(existing_profile))

    update_calls = []
    monkeypatch.setattr(
        "services.user_service.update_document",
        lambda collection, doc_id, updates: update_calls.append((collection, doc_id, updates)),
    )
    # create_document must NOT be called in this branch.
    monkeypatch.setattr(
        "services.user_service.create_document",
        lambda *a, **k: (_ for _ in ()).throw(AssertionError("create_document should not be called for an existing user")),
    )

    user = AuthenticatedUser(uid=FAKE_UID, email="a@b.com", display_name="A B")
    profile = user_service.get_or_create_user_profile(user)

    assert len(update_calls) == 1
    assert update_calls[0][1] == FAKE_UID
    assert "lastLoginAt" in update_calls[0][2]
    # Existing fields (predictionCount) are preserved, not reset.
    assert profile["predictionCount"] == 7


def test_increment_prediction_count_uses_atomic_increment(monkeypatch):
    captured = {}

    def fake_update_document(collection, document_id, updates):
        captured["collection"] = collection
        captured["document_id"] = document_id
        captured["updates"] = updates

    monkeypatch.setattr("services.user_service.update_document", fake_update_document)

    user_service.increment_prediction_count(FAKE_UID)

    assert captured["document_id"] == FAKE_UID
    assert type(captured["updates"]["predictionCount"]).__name__ == "Increment"