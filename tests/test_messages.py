"""Tests for the send-message endpoint."""


def _create_session(client, user_id="user_test"):
    resp = client.post("/api/v1/sessions", json={"user_id": user_id})
    assert resp.status_code == 201
    return resp.json()["session_id"]


def test_send_message_success(client, mock_generate_reply):
    sid = _create_session(client)
    resp = client.post(
        f"/api/v1/sessions/{sid}/messages",
        json={"message": "Hello, I need help."},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["reply"] == "Mocked AI reply"
    assert "timestamp" in data


def test_send_message_calls_generate_reply(client, mock_generate_reply):
    sid = _create_session(client)
    client.post(
        f"/api/v1/sessions/{sid}/messages",
        json={"message": "Test message"},
    )
    mock_generate_reply.assert_called_once()


def test_send_message_session_not_found(client, mock_generate_reply):
    resp = client.post(
        "/api/v1/sessions/nonexistent-id/messages",
        json={"message": "Hello"},
    )
    assert resp.status_code == 404


def test_send_message_empty_string(client, mock_generate_reply):
    sid = _create_session(client)
    resp = client.post(
        f"/api/v1/sessions/{sid}/messages",
        json={"message": ""},
    )
    assert resp.status_code == 422          # min_length=1


def test_send_message_too_long(client, mock_generate_reply):
    sid = _create_session(client)
    resp = client.post(
        f"/api/v1/sessions/{sid}/messages",
        json={"message": "x" * 2001},
    )
    assert resp.status_code == 422          # max_length=2000


def test_send_multiple_messages(client, mock_generate_reply):
    sid = _create_session(client)
    for msg in ["First", "Second", "Third"]:
        resp = client.post(
            f"/api/v1/sessions/{sid}/messages",
            json={"message": msg},
        )
        assert resp.status_code == 200
