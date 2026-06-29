"""Tests for session creation."""


def test_create_session_success(client):
    resp = client.post("/api/v1/sessions", json={"user_id": "user_abc"})
    assert resp.status_code == 201
    data = resp.json()
    assert "session_id" in data
    assert data["user_id"] == "user_abc"
    assert "created_at" in data


def test_create_session_missing_user_id(client):
    resp = client.post("/api/v1/sessions", json={})
    assert resp.status_code == 422          # Pydantic validation error


def test_create_session_returns_unique_ids(client):
    r1 = client.post("/api/v1/sessions", json={"user_id": "u1"})
    r2 = client.post("/api/v1/sessions", json={"user_id": "u1"})
    assert r1.json()["session_id"] != r2.json()["session_id"]


def test_health_endpoint(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json()["status"] == "running"
