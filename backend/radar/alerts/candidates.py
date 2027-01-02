"""Fail-closed, deterministic alert candidate and deduplication primitives.

This module creates auditable in-app alert candidates only. It does not send
push/email/Telegram messages, schedule retries, or claim delivery.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import StrEnum
import hashlib
import json


class AlertValidationError(ValueError):
    """Raised for malformed alert candidate input."""


class AlertState(StrEnum):
    CREATED = "CREATED"
    SUPPRESSED = "SUPPRESSED"


def _utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise AlertValidationError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


def _text(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise AlertValidationError(f"{field}_required")
    return value.strip()


@dataclass(frozen=True, slots=True)
class AlertCandidate:
    alert_type: str
    instrument_id: str
    rule_id: str
    rule_version: str
    evidence_ids: tuple[str, ...]
    source_ids: tuple[str, ...]
    event_window_id: str
    observed_at: datetime
    received_at: datetime
    created_at: datetime
    expires_at: datetime
    origin: str
    data_state: str
    capability_status: str
    freshness: str
    completeness: str
    units_verified: bool
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for field in ("alert_type", "instrument_id", "rule_id", "rule_version", "event_window_id"):
            object.__setattr__(self, field, _text(getattr(self, field), field))
        for field in ("evidence_ids", "source_ids"):
            values = getattr(self, field)
            if not isinstance(values, tuple) or not values or any(
                not isinstance(item, str) or not item.strip() for item in values
            ):
                raise AlertValidationError(f"{field}_invalid")
        if len(set(self.evidence_ids)) != len(self.evidence_ids):
            raise AlertValidationError("duplicate_evidence_id")
        if len(set(self.source_ids)) != len(self.source_ids):
            raise AlertValidationError("duplicate_source_id")
        if not isinstance(self.units_verified, bool):
            raise AlertValidationError("units_verified_must_be_boolean")
        if not isinstance(self.limitations, tuple) or any(
            not isinstance(item, str) or not item.strip() for item in self.limitations
        ):
            raise AlertValidationError("limitations_invalid")
        for field in ("origin", "data_state", "capability_status", "freshness", "completeness"):
            object.__setattr__(self, field, _text(getattr(self, field), field))
        stamps = []
        for field in ("observed_at", "received_at", "created_at", "expires_at"):
            stamp = _utc(getattr(self, field), field)
            object.__setattr__(self, field, stamp)
            stamps.append(stamp)
        if not stamps[0] <= stamps[1] <= stamps[2] < stamps[3]:
            raise AlertValidationError("alert_timestamps_invalid")

    @property
    def idempotency_key(self) -> str:
        payload = {
            "alert_type": self.alert_type,
            "instrument_id": self.instrument_id,
            "rule_id": self.rule_id,
            "rule_version": self.rule_version,
            "evidence_ids": sorted(self.evidence_ids),
            "event_window_id": self.event_window_id,
        }
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
        return hashlib.sha256(encoded).hexdigest()

    def suppression_reasons(self) -> tuple[str, ...]:
        reasons: list[str] = []
        if self.origin not in {"LIVE", "DELAYED"}:
            reasons.append("origin_not_verified_live_or_delayed")
        if self.data_state not in {"LIVE", "DELAYED"}:
            reasons.append("data_state_not_eligible")
        if self.capability_status != "SUPPORTED":
            reasons.append("source_capability_not_supported")
        if self.freshness != "FRESH":
            reasons.append("evidence_not_fresh")
        if self.completeness != "COMPLETE":
            reasons.append("evidence_incomplete")
        if not self.units_verified:
            reasons.append("units_unverified")
        return tuple(reasons)


@dataclass(frozen=True, slots=True)
class AlertDecision:
    idempotency_key: str
    state: AlertState
    reasons: tuple[str, ...]
    evidence_ids: tuple[str, ...]
    source_ids: tuple[str, ...]
    created_at: datetime
    expires_at: datetime
    delivery_status: str = "NOT_ATTEMPTED"


def evaluate_alert(candidate: AlertCandidate) -> AlertDecision:
    """Return CREATED only when all source/evidence gates pass; never sends."""
    if not isinstance(candidate, AlertCandidate):
        raise AlertValidationError("candidate_type_invalid")
    reasons = candidate.suppression_reasons()
    return AlertDecision(
        idempotency_key=candidate.idempotency_key,
        state=AlertState.SUPPRESSED if reasons else AlertState.CREATED,
        reasons=reasons,
        evidence_ids=candidate.evidence_ids,
        source_ids=candidate.source_ids,
        created_at=candidate.created_at,
        expires_at=candidate.expires_at,
    )
