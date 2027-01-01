from datetime import datetime, timedelta, timezone
import sqlite3

import pytest

from radar.alerts.candidates import AlertState, evaluate_alert
from radar.alerts.store import list_alert_decisions, persist_alert_decision
from radar.db.migrations import apply_migrations

BASE = datetime(2026, 1, 1, tzinfo=timezone.utc)


def candidate(**overrides):
    from radar.alerts.candidates import AlertCandidate
    values = dict(
        alert_type="INDICATOR_CROSS", instrument_id="BTC-USDT",
        rule_id="trend.ema_cross", rule_version="1",
        evidence_ids=("ev-1", "ev-2"), source_ids=("binance",),
        event_window_id="5m:2026-01-01T00:00Z",
        observed_at=BASE, received_at=BASE + timedelta(seconds=1),
        created_at=BASE + timedelta(seconds=2), expires_at=BASE + timedelta(minutes=5),
        origin="LIVE", data_state="LIVE", capability_status="SUPPORTED",
        freshness="FRESH", completeness="COMPLETE", units_verified=True,
    )
    values.update(overrides)
    return AlertCandidate(**values)


def database():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    return conn


def test_alert_decision_persists_and_duplicate_replay_is_idempotent():
    conn = database()
    item = candidate()
    decision = evaluate_alert(item)
    assert persist_alert_decision(conn, item, decision) == "INSERTED"
    assert persist_alert_decision(conn, item, decision) == "UNCHANGED"
    assert conn.execute("SELECT COUNT(*) FROM alert_records").fetchone()[0] == 1
    row = conn.execute("SELECT delivery_status,state FROM alert_records").fetchone()
    assert tuple(row) == ("NOT_ATTEMPTED", "CREATED")
    conn.close()


def test_suppressed_decision_is_auditable_but_not_in_active_feed():
    conn = database()
    item = candidate(origin="TEST_FIXTURE", data_state="TEST_FIXTURE")
    decision = evaluate_alert(item)
    assert decision.state == AlertState.SUPPRESSED
    assert persist_alert_decision(conn, item, decision) == "INSERTED"
    assert list_alert_decisions(conn, as_of=BASE + timedelta(minutes=1)) == []
    rows = list_alert_decisions(
        conn, as_of=BASE + timedelta(minutes=1), include_suppressed=True
    )
    assert len(rows) == 1
    assert rows[0]["state"] == "SUPPRESSED"
    assert "origin_not_verified_live_or_delayed" in rows[0]["reasons"]
    conn.close()


def test_expired_alert_is_not_returned_by_as_of_reader():
    conn = database()
    item = candidate()
    persist_alert_decision(conn, item, evaluate_alert(item))
    assert list_alert_decisions(
        conn, as_of=BASE + timedelta(minutes=6)
    ) == []
    conn.close()


def test_instrument_filter_is_applied():
    conn = database()
    item = candidate()
    persist_alert_decision(conn, item, evaluate_alert(item))
    assert list_alert_decisions(
        conn, as_of=BASE + timedelta(minutes=1), instrument_id="ETH-USDT"
    ) == []
    assert len(list_alert_decisions(
        conn, as_of=BASE + timedelta(minutes=1), instrument_id="BTC-USDT"
    )) == 1
    conn.close()


def test_idempotency_key_conflict_fails_closed():
    conn = database()
    item = candidate()
    decision = evaluate_alert(item)
    persist_alert_decision(conn, item, decision)
    with pytest.raises(ValueError, match="alert_idempotency_key_payload_conflict"):
        persist_alert_decision(
            conn, item, type(decision)(
                idempotency_key=decision.idempotency_key,
                state=AlertState.SUPPRESSED,
                reasons=("manual_conflict",),
                evidence_ids=decision.evidence_ids,
                source_ids=decision.source_ids,
                created_at=decision.created_at,
                expires_at=decision.expires_at,
            )
        )
    conn.close()


def test_migration_014_is_additive_and_idempotent():
    conn = sqlite3.connect(":memory:")
    applied = apply_migrations(conn)
    assert 14 in applied
    assert apply_migrations(conn) == []
    tables = {row[0] for row in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )}
    assert "alert_records" in tables
    conn.close()
