"""Transparent weighted evidence aggregation without probability claims.

The module requires an explicit research profile and upstream family scores.
It does not learn weights, infer missing values, or produce calibrated confidence.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN
from typing import Literal

from radar.analytics.owner_school import BLOCKING_CHALLENGES, CHALLENGE_FLAGS, FAMILY_IDS

D = Decimal


class ScoringContractError(ValueError):
    """Raised when a scoring profile or evidence envelope is invalid."""


@dataclass(frozen=True, slots=True)
class ResearchScoringProfile:
    profile_id: str
    version: str
    source_reference: str
    weights: tuple[tuple[str, Decimal], ...]
    status: Literal["RESEARCH_ONLY"] = "RESEARCH_ONLY"


@dataclass(frozen=True, slots=True)
class FamilyScoreEvidence:
    family_id: str
    score: Decimal
    status: Literal["READY", "UNVERIFIED", "MISSING", "STALE", "CONFLICTED", "ERROR"]
    observed_at: datetime
    max_age_seconds: int
    evidence_ids: tuple[str, ...]
    source_ids: tuple[str, ...]
    challenge_flags: tuple[str, ...] = ()
    market_id: str = ""
    timeframe: str = ""


@dataclass(frozen=True, slots=True)
class ResearchScoreResult:
    profile_id: str
    profile_version: str
    market_id: str
    timeframe: str
    as_of: datetime
    status: Literal[
        "SCORED_RESEARCH_ONLY", "INSUFFICIENT_EVIDENCE", "STALE",
        "BLOCKED", "CONFLICTED", "ERROR",
    ]
    score: Decimal | None
    confidence_status: Literal["UNCALIBRATED"]
    probability: None
    evidence_ids: tuple[str, ...]
    source_ids: tuple[str, ...]
    invalidation_flags: tuple[str, ...]
    unavailable_families: tuple[str, ...]
    limitations: tuple[str, ...]


def _utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ScoringContractError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


def _decimal(value: Decimal, field: str) -> Decimal:
    try:
        number = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ScoringContractError(f"{field}_invalid_decimal") from exc
    if not number.is_finite():
        raise ScoringContractError(f"{field}_non_finite")
    return number


def validate_profile(profile: ResearchScoringProfile) -> tuple[tuple[str, Decimal], ...]:
    if not isinstance(profile, ResearchScoringProfile):
        raise ScoringContractError("research_profile_required")
    if any(not isinstance(value, str) or not value.strip() for value in (
        profile.profile_id, profile.version, profile.source_reference
    )):
        raise ScoringContractError("research_profile_identity_invalid")
    if profile.status != "RESEARCH_ONLY":
        raise ScoringContractError("only_research_only_profiles_supported")
    if not isinstance(profile.weights, tuple) or not profile.weights:
        raise ScoringContractError("profile_weights_required")
    seen: set[str] = set()
    normalized: list[tuple[str, Decimal]] = []
    for family_id, weight in profile.weights:
        if family_id not in FAMILY_IDS:
            raise ScoringContractError("profile_family_unknown")
        if family_id in seen:
            raise ScoringContractError("profile_family_duplicate")
        seen.add(family_id)
        value = _decimal(weight, "profile_weight")
        if value < 0 or value > 1:
            raise ScoringContractError("profile_weight_out_of_range")
        normalized.append((family_id, value))
    if sum((weight for _, weight in normalized), D("0")) != D("1"):
        raise ScoringContractError("profile_weights_must_sum_to_one")
    return tuple(sorted(normalized))


def score_research_evidence(
    profile: ResearchScoringProfile,
    evidence: tuple[FamilyScoreEvidence, ...] | list[FamilyScoreEvidence],
    *,
    market_id: str,
    timeframe: str,
    as_of: datetime,
) -> ResearchScoreResult:
    weights = validate_profile(profile)
    if not isinstance(evidence, (tuple, list)):
        raise ScoringContractError("evidence_collection_invalid")
    if not isinstance(market_id, str) or not market_id.strip() or not isinstance(timeframe, str) or not timeframe.strip():
        raise ScoringContractError("market_or_timeframe_invalid")
    instant = _utc(as_of, "as_of")
    by_family: dict[str, FamilyScoreEvidence] = {}
    seen_ids: set[str] = set()
    evidence_ids: list[str] = []
    source_ids: list[str] = []
    flags: set[str] = set()
    for item in evidence:
        if not isinstance(item, FamilyScoreEvidence):
            raise ScoringContractError("family_score_evidence_invalid")
        if item.family_id not in FAMILY_IDS or item.family_id in by_family:
            raise ScoringContractError("family_score_identity_invalid_or_duplicate")
        if item.market_id != market_id or item.timeframe != timeframe:
            raise ScoringContractError("family_score_market_or_timeframe_mismatch")
        score = _decimal(item.score, "family_score")
        if score < 0 or score > 100:
            raise ScoringContractError("family_score_out_of_range")
        if item.status not in {"READY", "UNVERIFIED", "MISSING", "STALE", "CONFLICTED", "ERROR"}:
            raise ScoringContractError("family_score_status_invalid")
        if isinstance(item.max_age_seconds, bool) or not isinstance(item.max_age_seconds, int) or item.max_age_seconds <= 0:
            raise ScoringContractError("family_score_max_age_invalid")
        if not isinstance(item.evidence_ids, tuple) or not isinstance(item.source_ids, tuple) or not item.evidence_ids or not item.source_ids:
            raise ScoringContractError("family_score_lineage_required")
        if any(not isinstance(value, str) or not value.strip() for value in (*item.evidence_ids, *item.source_ids)):
            raise ScoringContractError("family_score_lineage_invalid")
        if not isinstance(item.challenge_flags, tuple):
            raise ScoringContractError("family_score_challenges_invalid")
        if any(not isinstance(flag, str) or flag not in CHALLENGE_FLAGS for flag in item.challenge_flags):
            raise ScoringContractError("family_score_challenge_unknown")
        stamp = _utc(item.observed_at, "family_score_observed_at")
        if stamp > instant:
            raise ScoringContractError("future_family_score")
        for evidence_id in item.evidence_ids:
            if evidence_id in seen_ids:
                raise ScoringContractError("duplicate_family_score_evidence")
            seen_ids.add(evidence_id)
            evidence_ids.append(evidence_id)
        source_ids.extend(item.source_ids)
        flags.update(item.challenge_flags)
        by_family[item.family_id] = item

    required = {family for family, _ in weights}
    unavailable = required - {
        family for family, item in by_family.items() if item.status == "READY"
        and (instant - _utc(item.observed_at, "family_score_observed_at")).total_seconds() <= item.max_age_seconds
    }
    status: Literal["SCORED_RESEARCH_ONLY", "INSUFFICIENT_EVIDENCE", "STALE", "BLOCKED", "CONFLICTED", "ERROR"]
    result_score: Decimal | None = None
    if flags.intersection(BLOCKING_CHALLENGES):
        status = "BLOCKED"
    elif any(item.status == "CONFLICTED" for item in by_family.values()):
        status = "CONFLICTED"
    elif any(item.status == "ERROR" for item in by_family.values()):
        status = "ERROR"
    elif any(item.status == "STALE" or (instant - _utc(item.observed_at, "family_score_observed_at")).total_seconds() > item.max_age_seconds for item in by_family.values()):
        status = "STALE"
    elif unavailable:
        status = "INSUFFICIENT_EVIDENCE"
    else:
        result_score = sum(
            (by_family[family].score * weight for family, weight in weights),
            D("0"),
        ).quantize(D("0.01"), rounding=ROUND_HALF_EVEN)
        status = "SCORED_RESEARCH_ONLY"

    return ResearchScoreResult(
        profile.profile_id, profile.version, market_id, timeframe, instant,
        status, result_score, "UNCALIBRATED", None,
        tuple(dict.fromkeys(evidence_ids)), tuple(dict.fromkeys(source_ids)),
        tuple(sorted(flags)), tuple(sorted(unavailable)),
        ("research_only_weighted_score", "confidence_uncalibrated", "probability_not_available", "not_a_trade_recommendation"),
    )
