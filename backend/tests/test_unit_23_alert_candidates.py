from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from radar.alerts.candidates import (
    AlertCandidate, AlertDecision, AlertState, AlertValidationError, evaluate_alert,
)

BASE = datetime(2026, 1, 1, tzinfo=timezone.utc)


def candidate(**overrides):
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


def test_eligible_candidate_creates_in_app_record_without_claiming_delivery():
    decision = evaluate_alert(candidate())
    assert decision.state == AlertState.CREATED
    assert decision.reasons == ()
    assert decision.delivery_status == "NOT_ATTEMPTED"


def test_replay_has_same_idempotency_key():
    first = evaluate_alert(candidate())
    replay = evaluate_alert(candidate())
    assert first.idempotency_key == replay.idempotency_key


def test_evidence_order_does_not_change_idempotency_key():
    first = evaluate_alert(candidate(evidence_ids=("ev-1", "ev-2")))
    replay = evaluate_alert(candidate(evidence_ids=("ev-2", "ev-1")))
    assert first.idempotency_key == replay.idempotency_key


@pytest.mark.parametrize("changes,reason", [
    ({"origin": "TEST_FIXTURE", "data_state": "TEST_FIXTURE"}, "origin_not_verified_live_or_delayed"),
    ({"data_state": "PARTIAL"}, "data_state_not_eligible"),
    ({"capability_status": "UNTESTED"}, "source_capability_not_supported"),
    ({"freshness": "STALE"}, "evidence_not_fresh"),
    ({"completeness": "PARTIAL"}, "evidence_incomplete"),
    ({"units_verified": False}, "units_unverified"),
])
def test_unverified_or_incomplete_inputs_are_suppressed(changes, reason):
    decision = evaluate_alert(candidate(**changes))
    assert decision.state == AlertState.SUPPRESSED
    assert reason in decision.reasons


def test_unknown_source_state_never_becomes_eligible():
    decision = evaluate_alert(candidate(origin="ADAPTER_REQUIRED", data_state="ADAPTER_REQUIRED"))
    assert decision.state == AlertState.SUPPRESSED


def test_duplicate_evidence_ids_are_rejected():
    with pytest.raises(AlertValidationError, match="duplicate_evidence_id"):
        candidate(evidence_ids=("same", "same"))


def test_naive_timestamps_are_rejected():
    with pytest.raises(AlertValidationError, match="observed_at_must_be_timezone_aware"):
        candidate(observed_at=datetime(2026, 1, 1))


def test_alert_expiry_must_follow_creation():
    with pytest.raises(AlertValidationError, match="alert_timestamps_invalid"):
        candidate(expires_at=BASE + timedelta(seconds=2))


def test_missing_evidence_is_rejected():
    with pytest.raises(AlertValidationError, match="evidence_ids_invalid"):
        candidate(evidence_ids=())


def test_different_evidence_or_event_window_creates_distinct_key():
    first = candidate()
    changed = candidate(evidence_ids=("ev-3",), event_window_id="5m:next")
    assert first.idempotency_key != changed.idempotency_key
