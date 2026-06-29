"""Tests for the rate-limiting middleware."""
from unittest.mock import patch
import time


def test_rate_limit_allows_normal_requests(client, mock_generate_reply):
    sid = client.post("/api/v1/sessions", json={"user_id": "u"}).json()["session_id"]
    for _ in range(5):
        resp = client.get(f"/api/v1/sessions/{sid}/history")
        assert resp.status_code == 200


def test_rate_limit_blocks_after_60_requests(client):
    """Simulate 61 rapid requests from the same IP – the 61st should be 429."""
    import app.main as main_module

    # Inject 60 timestamps in the last second for the test client IP
    fake_ip = "testclient"
    now = time.time()
    main_module._requests[fake_ip] = [now] * 60

    resp = client.get("/")
    assert resp.status_code == 429
    assert "Rate limit exceeded" in resp.json()["detail"]

    # Clean up
    del main_module._requests[fake_ip]
