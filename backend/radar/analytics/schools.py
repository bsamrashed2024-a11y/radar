"""Fail-closed contracts for deterministic analysis-school evaluation.

This first implementation slice validates evidence eligibility only. It does not
produce directional findings, forecasts, scores, or trading instructions.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal

SchoolStatus = Literal[
    "READY", "INSUFFICIENT_HISTORY", "UNVERIFIED", "STALE",
    "CONFLICTED", "NOT_APPLICABLE", "ERROR",
]


class SchoolContractError(ValueError):
    """Raised when a school definition violates its immutable contract."""


@dataclass(frozen=True, slots=True)
class SchoolDefinition:
    school_id: str
    version: str
    name: str
    family: str
    required_indicators: tuple[str, ...]
    allowed_timeframes: tuple[str, ...]
    max_age_seconds: int
    closed_candles_only: bool = True

    def __post_init__(self) -> None:
        if not self.school_id or not self.version or not self.name or not self.family:
            raise SchoolContractError("school_identity_incomplete")
        if not self.required_indicators or len(set(self.required_indicators)) != len(self.required_indicators):
            raise SchoolContractError("school_required_indicators_invalid")
        if not self.allowed_timeframes or len(set(self.allowed_timeframes)) != len(self.allowed_timeframes):
            raise SchoolContractError("school_timeframes_invalid")
        if isinstance(self.max_age_seconds, bool) or self.max_age_seconds <= 0:
            raise SchoolContractError("school_max_age_invalid")


@dataclass(frozen=True, slots=True)
class SchoolEvidence:
    evidence_id: str
    indicator_id: str
    market_id: str
    timeframe: str
    status: str
    evaluated_at: datetime
    candle_closed: bool
    value_present: bool = True


@dataclass(frozen=True, slots=True)
class SchoolEvaluation:
    school_id: str
    school_version: str
    market_id: str
    timeframe: str
    as_of: datetime
    status: SchoolStatus
    evidence_ids: tuple[str, ...]
    reasons: tuple[str, ...]


def _aware_utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise SchoolContractError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


def evaluate_school_inputs(
    definition: SchoolDefinition,
    evidence: tuple[SchoolEvidence, ...] | list[SchoolEvidence],
    *,
    market_id: str,
    timeframe: str,
    as_of: datetime,
) -> SchoolEvaluation:
    """Validate a complete, same-market, same-timeframe, as-of evidence set."""
    instant = _aware_utc(as_of, "as_of")
    if not market_id or timeframe not in definition.allowed_timeframes:
        return SchoolEvaluation(
            definition.school_id, definition.version, market_id, timeframe,
            instant, "NOT_APPLICABLE", (), ("market_or_timeframe_not_allowed",),
        )

    by_indicator: dict[str, SchoolEvidence] = {}
    reasons: list[str] = []
    selected: list[SchoolEvidence] = []
    for item in evidence:
        if item.indicator_id not in definition.required_indicators:
            continue
        if item.indicator_id in by_indicator:
            reasons.append("duplicate_indicator_evidence")
            continue
        by_indicator[item.indicator_id] = item
        selected.append(item)

    missing = [key for key in definition.required_indicators if key not in by_indicator]
    if missing:
        reasons.append("required_evidence_missing")

    for item in selected:
        stamp = _aware_utc(item.evaluated_at, "evidence_evaluated_at")
        if item.market_id != market_id or item.timeframe != timeframe:
            reasons.append("evidence_identity_mismatch")
        if stamp > instant:
            reasons.append("future_evidence")
        elif (instant - stamp).total_seconds() > definition.max_age_seconds:
            reasons.append("stale_evidence")
        if definition.closed_candles_only and not item.candle_closed:
            reasons.append("open_candle")
        if item.status != "READY" or not item.value_present:
            reasons.append("evidence_unverified")

    unique_reasons = tuple(dict.fromkeys(reasons))
    if "duplicate_indicator_evidence" in unique_reasons or "evidence_identity_mismatch" in unique_reasons:
        status: SchoolStatus = "CONFLICTED"
    elif "future_evidence" in unique_reasons or "stale_evidence" in unique_reasons:
        status = "STALE"
    elif "open_candle" in unique_reasons or "evidence_unverified" in unique_reasons:
        status = "UNVERIFIED"
    elif missing:
        status = "INSUFFICIENT_HISTORY"
    else:
        status = "READY"

    return SchoolEvaluation(
        definition.school_id, definition.version, market_id, timeframe,
        instant, status, tuple(item.evidence_id for item in selected), unique_reasons,
    )
