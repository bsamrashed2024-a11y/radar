from datetime import datetime, timezone

import pytest

from radar.alerts.candidates import AlertDecision, AlertState
from radar.alerts.preferences import (
    AlertPreferenceError,
    AlertPreferences,
    evaluate_alert_preferences,
)


def decision(state=AlertState.CREATED):
    return AlertDecision(
        "key", state, (), ("evidence-1",), ("source-1",),
        datetime(2027, 1, 1, tzinfo=timezone.utc),
        datetime(2027, 1, 2, tzinfo=timezone.utc),
    )


def test_opt_in_is_required_before_alert_delivery_eligibility():
    result = evaluate_alert_preferences(
        decision(), AlertPreferences(False, "UTC"),
        at=datetime(2027, 1, 1, 12, tzinfo=timezone.utc),
    )
    assert not result.eligible
    assert result.reasons == ("user_not_opted_in",)


def test_quiet_hours_block_inside_same_day_window():
    result = evaluate_alert_preferences(
        decision(), AlertPreferences(True, "UTC", quiet_start="09:00", quiet_end="17:00"),
        at=datetime(2027, 1, 1, 12, tzinfo=timezone.utc),
    )
    assert not result.eligible
    assert result.reasons == ("user_quiet_hours",)


def test_quiet_hours_allow_outside_window():
    result = evaluate_alert_preferences(
        decision(), AlertPreferences(True, "UTC", quiet_start="09:00", quiet_end="17:00"),
        at=datetime(2027, 1, 1, 18, tzinfo=timezone.utc),
    )
    assert result.eligible
    assert result.reasons == ()


def test_quiet_hours_support_midnight_crossing():
    result = evaluate_alert_preferences(
        decision(), AlertPreferences(True, "UTC", quiet_start="22:00", quiet_end="07:00"),
        at=datetime(2027, 1, 2, 2, tzinfo=timezone.utc),
    )
    assert not result.eligible
    assert result.reasons == ("user_quiet_hours",)


def test_suppressed_decision_never_becomes_delivery_eligible():
    result = evaluate_alert_preferences(
        decision(AlertState.SUPPRESSED), AlertPreferences(True, "UTC"),
        at=datetime(2027, 1, 1, 12, tzinfo=timezone.utc),
    )
    assert not result.eligible
    assert result.reasons == ("alert_decision_not_created",)


@pytest.mark.parametrize("kwargs", [
    {"timezone_name": "Not/A_Real_Zone"},
    {"timezone_name": "UTC", "quiet_start": "25:00", "quiet_end": "07:00"},
    {"timezone_name": "UTC", "quiet_start": "22:00"},
    {"timezone_name": "UTC", "quiet_start": "08:00", "quiet_end": "08:00"},
])
def test_invalid_preference_policy_fails_closed(kwargs):
    values = {"opted_in": True, **kwargs}
    with pytest.raises(AlertPreferenceError):
        AlertPreferences(**values)


def test_evaluation_requires_timezone_aware_instant():
    with pytest.raises(AlertPreferenceError, match="evaluation_time_must_be_timezone_aware"):
        evaluate_alert_preferences(
            decision(), AlertPreferences(True, "UTC"), at=datetime(2027, 1, 1, 12)
        )
