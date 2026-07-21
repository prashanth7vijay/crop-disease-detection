def test_dashboard_stats_requires_authentication(client):
    response = client.get("/api/dashboard/stats")
    assert response.status_code == 401


def test_dashboard_stats_returns_service_payload(client, auth_headers, monkeypatch):
    fake_stats = {
        "totalPredictions": 12,
        "recentPredictions": [],
        "topDiseases": [{"diseaseName": "Early Blight", "count": 5}],
        "memberSince": "2026-01-01T00:00:00+00:00",
    }
    monkeypatch.setattr("services.dashboard_service.get_dashboard_stats", lambda uid: fake_stats)

    response = client.get("/api/dashboard/stats", headers=auth_headers)
    body = response.get_json()

    assert response.status_code == 200
    assert body["data"]["totalPredictions"] == 12
    assert body["data"]["topDiseases"][0]["diseaseName"] == "Early Blight"