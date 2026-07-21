from middleware.exceptions import ForbiddenError, NotFoundError


def test_list_history_requires_authentication(client):
    response = client.get("/api/history")
    assert response.status_code == 401


def test_list_history_returns_paginated_results(client, auth_headers, monkeypatch):
    fake_result = {
        "items": [{"predictionId": "pred_1", "diseaseName": "Healthy"}],
        "pagination": {"page": 1, "limit": 10, "totalItems": 1, "totalPages": 1},
    }
    monkeypatch.setattr("services.history_service.get_history", lambda **kwargs: fake_result)

    response = client.get("/api/history?page=1&limit=10", headers=auth_headers)
    body = response.get_json()

    assert response.status_code == 200
    assert body["data"]["pagination"]["totalItems"] == 1
    assert len(body["data"]["items"]) == 1


def test_list_history_rejects_invalid_limit(client, auth_headers):
    response = client.get("/api/history?page=1&limit=99999", headers=auth_headers)
    body = response.get_json()

    assert response.status_code == 422
    assert body["error_code"] == "VALIDATION_ERROR"


def test_search_history_passes_filters_through(client, auth_headers, monkeypatch):
    captured = {}

    def fake_search(**kwargs):
        captured.update(kwargs)
        return {"items": [], "pagination": {"page": 1, "limit": 10, "totalItems": 0, "totalPages": 1}}

    monkeypatch.setattr("services.history_service.search_history", fake_search)

    response = client.get(
        "/api/history/search?diseaseName=Early%20Blight&cropType=Tomato",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert captured["disease_name"] == "Early Blight"
    assert captured["crop_type"] == "Tomato"


def test_get_prediction_not_found_returns_404(client, auth_headers, monkeypatch):

    def fake_get_detail(**kwargs):
        raise NotFoundError("No prediction found with ID 'missing'.")

    monkeypatch.setattr("services.history_service.get_prediction_detail", fake_get_detail)

    response = client.get("/api/history/missing", headers=auth_headers)
    body = response.get_json()

    assert response.status_code == 404
    assert body["error_code"] == "NOT_FOUND"


def test_get_prediction_forbidden_for_other_users_data(client, auth_headers, monkeypatch):

    def fake_get_detail(**kwargs):
        raise ForbiddenError("You do not have access to this prediction.")

    monkeypatch.setattr("services.history_service.get_prediction_detail", fake_get_detail)

    response = client.get("/api/history/someone_elses_pred", headers=auth_headers)
    body = response.get_json()

    assert response.status_code == 403
    assert body["error_code"] == "FORBIDDEN"


def test_delete_prediction_success(client, auth_headers, monkeypatch):
    monkeypatch.setattr("services.history_service.delete_prediction", lambda **kwargs: None)

    response = client.delete("/api/history/pred_1", headers=auth_headers)
    body = response.get_json()

    assert response.status_code == 200
    assert body["success"] is True
    assert body["data"] is None