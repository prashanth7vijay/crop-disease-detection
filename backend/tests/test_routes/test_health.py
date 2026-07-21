def test_health_returns_200_and_success_envelope(client):
    response = client.get("/api/health")
    body = response.get_json()

    assert response.status_code == 200
    assert body["success"] is True
    assert "data" in body
    assert "model" in body["data"]
    assert "request_id" in body
    assert "timestamp" in body


def test_health_requires_no_authentication(client):
    response = client.get("/api/health")
    assert response.status_code != 401