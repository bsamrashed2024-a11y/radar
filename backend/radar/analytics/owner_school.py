"""Owner-defined integrated Radar school: evidence orchestration, not prediction.

The school preserves independent evidence families and their contradictions.
Upstream adapters own measurement and challenge detection; this module never
invents missing values, probabilities, consensus, or trading instructions.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal

from radar.analytics.schools import SchoolContractError, _aware_utc

OWNER_SCHOOL_ID = "owner.integrated_radar"  # Stable compatibility identifier.
OWNER_SCHOOL_DISPLAY_NAME = "BSAM ALARYQY"
OWNER_STRATEGY_ID = "bsam.alaryqy.strategy"
OWNER_STRATEGY_VERSION = "1.0.0"
OWNER_STRATEGY_STATUS = "RESEARCH_ONLY"
OWNER_SCHOOL_VERSION = "1.0.0"

FAMILY_IDS = (
    "price_trend", "momentum", "volatility", "volume_flow",
    "market_structure", "liquidity_microstructure", "derivatives",
    "onchain_whales", "tokenomics_supply", "sentiment_news",
    "macro_events", "cross_market_regime",
)
CORE_FAMILIES = frozenset({
    "price_trend", "momentum", "volatility", "volume_flow",
    "market_structure", "liquidity_microstructure",
})
FAMILY_STATUSES = frozenset({
    "READY", "UNVERIFIED", "MISSING", "STALE", "CONFLICTED",
    "NOT_APPLICABLE", "ERROR",
})
CHALLENGE_FLAGS = frozenset({
    "WASH_TRADING_SUSPECTED", "ORDERBOOK_SPOOFING_SUSPECTED",
    "SOURCE_CONFLICT", "LIQUIDITY_THIN", "CONCENTRATED_HOLDERS",
    "UNLOCK_EVENT_NEAR", "EXTREME_FUNDING", "OPEN_INTEREST_DIVERGENCE",
    "NEWS_UNVERIFIED", "MARKET_MANIPULATION_RISK", "CHAIN_ACTIVITY_ANOMALY",
    "TOKEN_CONTRACT_RISK", "EXCHANGE_OUTAGE", "CLOCK_SKEW_SUSPECTED",
    "DATA_GAP", "VOLUME_SEMANTICS_UNVERIFIED", "CROSS_MARKET_DIVERGENCE",
    "CORRELATION_BREAKDOWN", "REGULATORY_EVENT_RISK", "MACRO_EVENT_RISK",
})
BLOCKING_CHALLENGES = frozenset({
    "WASH_TRADING_SUSPECTED", "ORDERBOOK_SPOOFING_SUSPECTED",
    "SOURCE_CONFLICT", "MARKET_MANIPULATION_RISK", "TOKEN_CONTRACT_RISK",
    "EXCHANGE_OUTAGE", "CLOCK_SKEW_SUSPECTED", "DATA_GAP",
    "VOLUME_SEMANTICS_UNVERIFIED",
})


@dataclass(frozen=True, slots=True)
class SchoolFamilyEvidence:
    family_id: str
    market_id: str
    timeframe: str
    status: str
    evidence_ids: tuple[str, ...]
    source_ids: tuple[str, ...]
    correlation_group: str
    observed_at: datetime
    max_age_seconds: int
    finding: str
    challenge_flags: tuple[str, ...] = ()
    requires_closed_candle: bool = False
    candle_closed: bool = True


@dataclass(frozen=True, slots=True)
class OwnerSchoolResult:
    school_id: str
    version: str
    market_id: str
    timeframe: str
    as_of: datetime
    status: Literal["READY", "PARTIAL", "BLOCKED", "CONFLICTED", "ERROR"]
    family_findings: tuple[tuple[str, str, str], ...]
    evidence_ids: tuple[str, ...]
    source_ids: tuple[str, ...]
    challenge_flags: tuple[str, ...]
    blocking_reasons: tuple[str, ...]
    unavailable_families: tuple[str, ...]
    independence_groups: tuple[tuple[str, tuple[str, ...]], ...]


def evaluate_owner_school(
    evidence: tuple[SchoolFamilyEvidence, ...] | list[SchoolFamilyEvidence],
    *,
    market_id: str,
    timeframe: str,
    as_of: datetime,
) -> OwnerSchoolResult:
    """Combine validated family findings without collapsing disagreement.

    Each family must already be computed by its own validated upstream domain.
    Duplicate evidence IDs, unknown families/statuses/flags, future or stale
    evidence, and required open candles fail closed.
    """
    if not isinstance(evidence, (tuple, list)):
        raise SchoolContractError("owner_school_evidence_collection_invalid")
    if not isinstance(market_id, str) or not market_id.strip():
        raise SchoolContractError("owner_school_market_id_invalid")
    if not isinstance(timeframe, str) or not timeframe.strip():
        raise SchoolContractError("owner_school_timeframe_invalid")
    instant = _aware_utc(as_of, "owner_school_as_of")

    by_family: dict[str, SchoolFamilyEvidence] = {}
    seen_ids: set[str] = set()
    all_ids: list[str] = []
    all_sources: list[str] = []
    flags: set[str] = set()
    reasons: list[str] = []
    findings: list[tuple[str, str, str]] = []
    groups: dict[str, set[str]] = {}
    unavailable: set[str] = set()

    for item in evidence:
        if not isinstance(item, SchoolFamilyEvidence):
            raise SchoolContractError("owner_school_evidence_item_invalid")
        if not isinstance(item.family_id, str) or item.family_id not in FAMILY_IDS:
            raise SchoolContractError("owner_school_family_unknown")
        if item.family_id in by_family:
            reasons.append("duplicate_family_evidence")
            continue
        if any(not isinstance(value, str) or not value.strip() for value in (
            item.market_id, item.timeframe, item.finding, item.correlation_group
        )):
            raise SchoolContractError("owner_school_evidence_identity_invalid")
        if not isinstance(item.status, str) or item.status not in FAMILY_STATUSES:
            raise SchoolContractError("owner_school_family_status_unknown")
        if (not isinstance(item.evidence_ids, tuple) or not item.evidence_ids
                or not isinstance(item.source_ids, tuple) or not item.source_ids
                or any(not isinstance(x, str) or not x.strip()
                       for x in (*item.evidence_ids, *item.source_ids))):
            raise SchoolContractError("owner_school_lineage_invalid")
        if (isinstance(item.max_age_seconds, bool) or not isinstance(item.max_age_seconds, int)
                or item.max_age_seconds <= 0):
            raise SchoolContractError("owner_school_freshness_invalid")
        if not isinstance(item.requires_closed_candle, bool) or not isinstance(item.candle_closed, bool):
            raise SchoolContractError("owner_school_candle_flags_invalid")
        if not isinstance(item.challenge_flags, tuple):
            raise SchoolContractError("owner_school_challenge_flags_invalid")
        if any(not isinstance(flag, str) or flag not in CHALLENGE_FLAGS
               for flag in item.challenge_flags):
            raise SchoolContractError("owner_school_challenge_unknown")
        stamp = _aware_utc(item.observed_at, "owner_school_observed_at")
        if item.market_id != market_id or item.timeframe != timeframe:
            reasons.append("family_market_or_timeframe_mismatch")
        if stamp > instant:
            reasons.append("future_family_evidence")
        elif (instant - stamp).total_seconds() > item.max_age_seconds:
            reasons.append(f"stale_family:{item.family_id}")
        if item.requires_closed_candle and not item.candle_closed:
            reasons.append(f"open_candle:{item.family_id}")
        for evidence_id in item.evidence_ids:
            if evidence_id in seen_ids:
                reasons.append("duplicate_evidence_id")
            seen_ids.add(evidence_id)
            all_ids.append(evidence_id)
        all_sources.extend(item.source_ids)
        flags.update(item.challenge_flags)
        groups.setdefault(item.correlation_group, set()).update(item.source_ids)
        by_family[item.family_id] = item
        findings.append((item.family_id, item.status, item.finding))
        if item.status != "READY":
            unavailable.add(item.family_id)
        if item.status == "CONFLICTED":
            reasons.append(f"upstream_conflict:{item.family_id}")
        elif item.status == "ERROR":
            reasons.append(f"upstream_error:{item.family_id}")
        elif item.status in {"MISSING", "STALE", "UNVERIFIED"}:
            reasons.append(f"family_unavailable:{item.family_id}")

    missing_core = CORE_FAMILIES - set(by_family)
    unavailable.update(missing_core)
    if missing_core:
        reasons.append("core_families_missing")
    for family_id in CORE_FAMILIES.intersection(by_family):
        if by_family[family_id].status != "READY":
            reasons.append(f"core_family_not_ready:{family_id}")

    if "duplicate_evidence_id" in reasons or "duplicate_family_evidence" in reasons:
        status = "CONFLICTED"
    elif any(reason.startswith(("family_market_or_timeframe_mismatch", "future_family_evidence",
                                "stale_family:", "open_candle:", "upstream_conflict:"))
             for reason in reasons):
        status = "CONFLICTED" if any("conflict" in reason for reason in reasons) else "BLOCKED"
    elif any(reason.startswith("upstream_error:") for reason in reasons):
        status = "ERROR"
    elif missing_core or any(reason.startswith("core_family_not_ready:") for reason in reasons):
        status = "BLOCKED"
    elif flags.intersection(BLOCKING_CHALLENGES):
        status = "BLOCKED"
    elif unavailable:
        status = "PARTIAL"
    else:
        status = "READY"

    return OwnerSchoolResult(
        OWNER_SCHOOL_ID, OWNER_SCHOOL_VERSION, market_id, timeframe, instant,
        status, tuple(sorted(findings)), tuple(dict.fromkeys(all_ids)),
        tuple(dict.fromkeys(all_sources)), tuple(sorted(flags)),
        tuple(dict.fromkeys(reasons)), tuple(sorted(unavailable)),
        tuple(sorted((key, tuple(sorted(values))) for key, values in groups.items())),
    )
