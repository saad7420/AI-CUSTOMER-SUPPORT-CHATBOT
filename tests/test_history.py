"""Tests for the history endpoint."""


def _setup(client):
    sid = client.post("/api/v1/sessions", json={"user_id": "u"}).json()["session_id"]
    return sid


def test_history_empty_session(client):
    sid = _setup(client)
    resp = client.get(f"/api/v1/sessions/{sid}/history")
    assert resp.status_code == 200
    assert resp.json() == []


def test_history_contains_messages(client, mock_generate_reply):
    sid = _setup(client)
    client.post(f"/api/v1/sessions/{sid}/messages", json={"message": "Hi"})
    resp = client.get(f"/api/v1/sessions/{sid}/history")
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) == 2                  # 1 human + 1 ai
    assert items[0]["role"] == "human"
    assert items[0]["content"] == "Hi"
    assert items[1]["role"] == "ai"
    assert items[1]["content"] == "Mocked AI reply"


def test_history_order_preserved(client, mock_generate_reply):
    sid = _setup(client)
    for msg in ["First", "Second"]:
        client.post(f"/api/v1/sessions/{sid}/messages", json={"message": msg})
    items = client.get(f"/api/v1/sessions/{sid}/history").json()
    assert items[0]["content"] == "First"
    assert items[2]["content"] == "Second"


def test_history_session_not_found(client):
    resp = client.get("/api/v1/sessions/bad-id/history")
    # Returns empty list (session doesn't exist, no messages)
    assert resp.status_code == 200
    assert resp.json() == []


def test_history_isolated_between_sessions(client, mock_generate_reply):
    sid1 = _setup(client)
    sid2 = _setup(client)
    client.post(f"/api/v1/sessions/{sid1}/messages", json={"message": "Only in S1"})
    items2 = client.get(f"/api/v1/sessions/{sid2}/history").json()
    assert items2 == []
