from __future__ import annotations

import sqlite3
import uuid

import pytest
from fastapi.testclient import TestClient

from radar.ai.auth import AIAuthError, verify_ai_read_authorization
from radar.api import app


TOKEN = "unit-test-" + uuid.uuid4().hex


def test_bearer_auth_fails_closed_when_token_is_not_configured():
    with pytest.raises(AIAuthError) as error:
        verify_ai_read_authorization("Bearer " + TOKEN, None)
    assert error.value.code == "ai_auth_not_configured"
    assert error.value.service_unavailable is True


@pytest.mark.parametrize("header", [None, "", "Basic abc", "Bearer", "Bearer " + TOKEN + " "])
def test_bearer_auth_rejects_missing_or_malformed_headers(header):
    with pytest.raises(AIAuthError) as error:
        verify_ai_read_authorization(header, TOKEN)
    assert error.value.code == "ai_auth_required"


def test_bearer_auth_rejects_wrong_token_and_accepts_exact_token():
    with pytest.raises(AIAuthError) as error:
        verify_ai_read_authorization("Bearer wrong-token", TOKEN)
    assert error.value.code == "ai_auth_invalid"
    assert verify_ai_read_authorization("Bearer " + TOKEN, TOKEN) is None


def test_ai_api_returns_503_when_secret_is_not_configured(monkeypatch):
    monkeypatch.delenv("RADAR_AI_READ_TOKEN", raising=False)
    client = TestClient(app)
    response = client.post(
        "/api/v1/ai/tools/source.status.read",
        json={"source_id": "binance"},
    )
    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "ai_auth_not_configured"


def test_ai_api_rejects_unauthorized_request_before_opening_database(monkeypatch):
    monkeypatch.setenv("RADAR_AI_READ_TOKEN", TOKEN)

    def unexpected_open():
        raise AssertionError("database must not open before bearer authentication")

    monkeypatch.setattr("radar.api._open_ai_connection", unexpected_open)
    response = TestClient(app).post(
        "/api/v1/ai/tools/source.status.read",
        json={"source_id": "binance"},
    )
    assert response.status_code == 401
    assert response.json()["detail"]["code"] == "ai_auth_required"


def test_ai_api_invokes_only_allowlisted_read_tools_and_redacts_raw_errors(monkeypatch):
    monkeypatch.setenv("RADAR_AI_READ_TOKEN", TOKEN)
    connection = sqlite3.connect(":memory:", check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """CREATE TABLE source_status (
            source_id TEXT PRIMARY KEY,
            last_success_at TEXT,
            last_error_at TEXT,
            last_error TEXT,
            status TEXT NOT NULL,
            latency_ms INTEGER,
            updated_at TEXT NOT NULL
        )"""
    )
    connection.execute(
        """INSERT INTO source_status
           (source_id, last_success_at, last_error_at, last_error, status, latency_ms, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        ("binance", "2027-01-02T00:00:00Z", None, "private provider error", "ok", 12, "2027-01-02T00:00:01Z"),
    )
    monkeypatch.setattr("radar.api._open_ai_connection", lambda: connection)
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/tools/source.status.read",
        headers={"Authorization": "Bearer " + TOKEN},
        json={"source_id": "binance"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["capability_status"] == "NOT_ASSESSED"
    assert body["freshness"] == "UNASSESSED"
    assert body["production_eligible"] is False
    assert "private provider error" not in response.text

    # The route rejects unknown/write tool names before any handler is invoked.
    connection2 = sqlite3.connect(":memory:", check_same_thread=False)
    connection2.row_factory = sqlite3.Row
    monkeypatch.setattr("radar.api._open_ai_connection", lambda: connection2)
    denied = client.post(
        "/api/v1/ai/tools/database.write",
        headers={"Authorization": "Bearer " + TOKEN},
        json={},
    )
    assert denied.status_code == 400
    assert denied.json()["detail"]["code"] == "tool_not_allowlisted"
    connection2.close()
