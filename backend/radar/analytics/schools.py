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
EvidenceStatus = Literal["READY", "UNVERIFIED", "MISSING", "ERROR"]
KNOWN_EVIDENCE_STATUSES = frozenset({"READY", "UNVERIFIED", "MISSING", "ERROR"})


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
        identity = (self.school_id, self.version, self.name, self.family)
        if any(not isinstance(value, str) or not value.strip() for value in identity):
            raise SchoolContractError("school_identity_incomplete")
        if (not isinstance(self.required_indicators, tuple) or not self.required_indicators
                or any(not isinstance(value, str) or not value.strip() for value in self.required_indicators)
                or len(set(self.required_indicators)) != len(self.required_indicators)):
            raise SchoolContractError("school_required_indicators_invalid")
        if (not isinstance(self.allowed_timeframes, tuple) or not self.allowed_timeframes
                or any(not isinstance(value, str) or not value.strip() for value in self.allowed_timeframes)
                or len(set(self.allowed_timeframes)) != len(self.allowed_timeframes)):
            raise SchoolContractError("school_timeframes_invalid")
        if isinstance(self.max_age_seconds, bool) or not isinstance(self.max_age_seconds, int) or self.max_age_seconds <= 0:
            raise SchoolContractError("school_max_age_invalid")
        if not isinstance(self.closed_candles_only, bool):
            raise SchoolContractError("school_closed_candle_policy_invalid")


@dataclass(frozen=True, slots=True)
class SchoolEvidence:
    evidence_id: str
    indicator_id: str
    market_id: str
    timeframe: str
    status: EvidenceStatus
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
    if not isinstance(definition, SchoolDefinition):
        raise SchoolContractError("school_definition_invalid")
    if not isinstance(evidence, (tuple, list)):
        raise SchoolContractError("evidence_collection_invalid")
    if (not isinstance(market_id, str) or not market_id.strip()
            or not isinstance(timeframe, str) or not timeframe.strip()):
        raise SchoolContractError("market_or_timeframe_invalid")
    instant = _aware_utc(as_of, "as_of")
    if not market_id.strip() or timeframe not in definition.allowed_timeframes:
        return SchoolEvaluation(
            definition.school_id, definition.version, market_id, timeframe,
            instant, "NOT_APPLICABLE", (), ("market_or_timeframe_not_allowed",),
        )

    by_indicator: dict[str, SchoolEvidence] = {}
    seen_evidence_ids: set[str] = set()
    reasons: list[str] = []
    selected: list[SchoolEvidence] = []
    for item in evidence:
        if not isinstance(item, SchoolEvidence):
            raise SchoolContractError("evidence_item_invalid")
        if not all(isinstance(value, str) and value.strip() for value in (
            item.evidence_id, item.indicator_id, item.market_id, item.timeframe, item.status
        )):
            raise SchoolContractError("evidence_identity_incomplete")
        if not isinstance(item.candle_closed, bool) or not isinstance(item.value_present, bool):
            raise SchoolContractError("evidence_flags_invalid")
        if item.evidence_id in seen_evidence_ids:
            reasons.append("duplicate_evidence_id")
            continue
        seen_evidence_ids.add(item.evidence_id)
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
        if item.status == "ERROR":
            reasons.append("evidence_error")
        elif item.status not in KNOWN_EVIDENCE_STATUSES:
            reasons.append("evidence_status_unknown")
        elif item.status != "READY" or not item.value_present:
            reasons.append("evidence_unverified")

    unique_reasons = tuple(dict.fromkeys(reasons))
    if any(reason in unique_reasons for reason in (
        "duplicate_evidence_id", "duplicate_indicator_evidence", "evidence_identity_mismatch"
    )):
        status: SchoolStatus = "CONFLICTED"
    elif "evidence_error" in unique_reasons:
        status = "ERROR"
    elif "future_evidence" in unique_reasons or "stale_evidence" in unique_reasons:
        status = "STALE"
    elif any(reason in unique_reasons for reason in (
        "open_candle", "evidence_unverified", "evidence_status_unknown"
    )):
        status = "UNVERIFIED"
    elif missing:
        status = "INSUFFICIENT_HISTORY"
    else:
        status = "READY"

    return SchoolEvaluation(
        definition.school_id, definition.version, market_id, timeframe,
        instant, status, tuple(item.evidence_id for item in selected), unique_reasons,
    )
