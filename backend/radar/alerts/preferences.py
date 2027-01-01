"""User preference gate for alert delivery eligibility (no delivery side effects).

This module makes opt-in and quiet-hours decisions explicit and auditable.
It never sends, queues, retries, or claims a notification was delivered.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time, timezone
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from radar.alerts.candidates import AlertDecision, AlertState


class AlertPreferenceError(ValueError):
    """Raised when a preference policy or evaluation instant is invalid."""


@dataclass(frozen=True, slots=True)
class AlertPreferences:
    opted_in: bool
    timezone_name: str
    allowed_alert_types: tuple[str, ...] | None = None
    quiet_start: str | None = None
    quiet_end: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.opted_in, bool):
            raise AlertPreferenceError("opted_in_must_be_boolean")
        if not isinstance(self.timezone_name, str) or not self.timezone_name.strip():
            raise AlertPreferenceError("timezone_required")
        try:
            ZoneInfo(self.timezone_name)
        except (ZoneInfoNotFoundError, ValueError):
            raise AlertPreferenceError("timezone_unknown") from None
        if self.allowed_alert_types is not None:
            if not isinstance(self.allowed_alert_types, tuple) or any(
                not isinstance(item, str) or not item.strip()
                for item in self.allowed_alert_types
            ):
                raise AlertPreferenceError("allowed_alert_types_invalid")
            if len(set(self.allowed_alert_types)) != len(self.allowed_alert_types):
                raise AlertPreferenceError("allowed_alert_types_duplicate")
        for field in ("quiet_start", "quiet_end"):
            value = getattr(self, field)
            if value is not None and (
                not isinstance(value, str) or not re.fullmatch(r"(?:[01]\\d|2[0-3]):[0-5]\\d", value)
            ):
                raise AlertPreferenceError(f"{field}_invalid")
        if (self.quiet_start is None) != (self.quiet_end is None):
            raise AlertPreferenceError("quiet_hours_must_have_both_bounds")
        if self.quiet_start is not None and self.quiet_start == self.quiet_end:
            raise AlertPreferenceError("quiet_hours_bounds_must_differ")


@dataclass(frozen=True, slots=True)
class AlertPreferenceResult:
    eligible: bool
    reasons: tuple[str, ...]
    evaluated_at: datetime
    local_time: str
    timezone_name: str


def _clock(value: str) -> time:
    hour, minute = (int(part) for part in value.split(":"))
    return time(hour, minute)


def evaluate_alert_preferences(
    decision: AlertDecision,
    preferences: AlertPreferences,
    *,
    at: datetime,
    alert_type: str | None = None,
) -> AlertPreferenceResult:
    """Apply opt-in, alert-type and local quiet-hour policy to a CREATED decision."""
    if not isinstance(decision, AlertDecision):
        raise AlertPreferenceError("alert_decision_invalid")
    if not isinstance(preferences, AlertPreferences):
        raise AlertPreferenceError("alert_preferences_invalid")
    if not isinstance(at, datetime) or at.tzinfo is None or at.utcoffset() is None:
        raise AlertPreferenceError("evaluation_time_must_be_timezone_aware")
    instant = at.astimezone(timezone.utc)
    local = instant.astimezone(ZoneInfo(preferences.timezone_name))
    reasons: list[str] = []
    if decision.state is not AlertState.CREATED:
        reasons.append("alert_decision_not_created")
    if not preferences.opted_in:
        reasons.append("user_not_opted_in")
    if preferences.allowed_alert_types is not None:
        if not isinstance(alert_type, str) or not alert_type.strip():
            reasons.append("alert_type_required_for_allowlist")
        elif alert_type not in preferences.allowed_alert_types:
            reasons.append("alert_type_not_allowed")
    if preferences.quiet_start is not None:
        current = local.timetz().replace(tzinfo=None)
        start, end = _clock(preferences.quiet_start), _clock(preferences.quiet_end)
        quiet = (start <= current < end) if start < end else (current >= start or current < end)
        if quiet:
            reasons.append("user_quiet_hours")
    return AlertPreferenceResult(
        not reasons, tuple(reasons), instant, local.isoformat(), preferences.timezone_name
    )
