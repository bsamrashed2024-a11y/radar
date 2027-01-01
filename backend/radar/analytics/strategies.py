"""Fail-closed, read-only strategy registry and evaluator.

Strategy conditions are supplied by validated upstream rule adapters. This module
never derives indicator values, prices, probabilities, position sizes or orders.
All definitions are research templates until an approved risk policy is supplied.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal

from radar.analytics.owner_school import OwnerSchoolResult

ConditionState = Literal["SATISFIED", "NOT_SATISFIED", "UNKNOWN"]
StrategyState = Literal[
    "READY", "NO_SETUP", "BLOCKED_INPUT", "BLOCKED_POLICY_REQUIRED",
    "STALE", "CONFLICTED", "ERROR",
]


class StrategyContractError(ValueError):
    """Raised when strategy inputs violate the immutable contract."""


@dataclass(frozen=True, slots=True)
class StrategyDefinition:
    strategy_id: str
    version: str
    name: str
    category: str
    required_families: tuple[str, ...]
    entry_condition_ids: tuple[str, ...]
    invalidation_condition_ids: tuple[str, ...]
    exit_condition_ids: tuple[str, ...]
    allowed_timeframes: tuple[str, ...]
    closed_candles_only: bool = True


@dataclass(frozen=True, slots=True)
class StrategyConditionEvidence:
    condition_id: str
    state: ConditionState
    evidence_ids: tuple[str, ...]
    source_ids: tuple[str, ...]
    observed_at: datetime
    explanation: str
    max_age_seconds: int


@dataclass(frozen=True, slots=True)
class StrategyEvaluation:
    strategy_id: str
    strategy_version: str
    market_id: str
    timeframe: str
    as_of: datetime
    state: StrategyState
    entry_findings: tuple[tuple[str, str], ...]
    invalidation_findings: tuple[tuple[str, str], ...]
    exit_findings: tuple[tuple[str, str], ...]
    evidence_ids: tuple[str, ...]
    source_ids: tuple[str, ...]
    risk_policy_id: str | None
    limitations: tuple[str, ...]


def _definition(strategy_id: str, name: str, category: str,
                families: tuple[str, ...], entries: tuple[str, ...],
                invalidations: tuple[str, ...], exits: tuple[str, ...]) -> StrategyDefinition:
    return StrategyDefinition(
        strategy_id, "1.0.0", name, category, families, entries,
        invalidations, exits, ("5m", "15m", "1h", "4h", "1d"), True,
    )


STRATEGY_REGISTRY: tuple[StrategyDefinition, ...] = (
    _definition("trend.following", "Trend Following", "trend",
        ("price_trend", "momentum"), ("trend_aligned", "momentum_confirmed"),
        ("trend_invalidated",), ("trend_exit", "time_exit")),
    _definition("breakout.confirmed", "Confirmed Breakout", "breakout",
        ("price_trend", "volume_flow", "market_structure"),
        ("structure_breakout", "volume_confirmed"), ("breakout_failed",),
        ("structure_target", "time_exit")),
    _definition("pullback.continuation", "Pullback Continuation", "pullback",
        ("price_trend", "momentum", "market_structure"),
        ("trend_aligned", "pullback_complete"), ("trend_invalidated",),
        ("structure_exit", "time_exit")),
    _definition("mean_reversion.range", "Range Mean Reversion", "mean_reversion",
        ("volatility", "market_structure"), ("range_confirmed", "reversion_triggered"),
        ("range_invalidated",), ("range_midpoint_exit", "time_exit")),
    _definition("momentum.expansion", "Momentum Expansion", "momentum",
        ("momentum", "volatility"), ("momentum_expanding", "volatility_confirmed"),
        ("momentum_failed",), ("momentum_exhausted", "time_exit")),
    _definition("volatility.squeeze_break", "Volatility Squeeze Break", "volatility",
        ("volatility", "volume_flow", "price_trend"),
        ("squeeze_confirmed", "breakout_confirmed"), ("breakout_failed",),
        ("volatility_normalized", "time_exit")),
    _definition("range.bound", "Range Bound Trading", "range",
        ("market_structure", "volatility"), ("range_confirmed", "boundary_signal"),
        ("range_invalidated",), ("range_opposite_boundary", "time_exit")),
    _definition("multi_timeframe.confirm", "Multi-Timeframe Confirmation", "multi_timeframe",
        ("price_trend", "momentum", "cross_market_regime"),
        ("higher_timeframe_aligned", "lower_timeframe_confirmed"),
        ("timeframe_conflict",), ("higher_timeframe_invalidated", "time_exit")),
    _definition("volume.continuation", "Volume Confirmed Continuation", "volume",
        ("volume_flow", "price_trend", "liquidity_microstructure"),
        ("volume_confirmed", "trend_aligned"), ("volume_divergence",),
        ("flow_reversal", "time_exit")),
    _definition("structure.reversal", "Structure Based Reversal", "structure",
        ("market_structure", "momentum", "liquidity_microstructure"),
        ("structure_reversal", "momentum_confirmed"), ("reversal_failed",),
        ("structure_target", "time_exit")),
    _definition("event.awareness", "Event Aware Avoidance", "event_avoidance",
        ("macro_events", "sentiment_news", "cross_market_regime"),
        ("event_clearance_confirmed",), ("high_impact_event_active",),
        ("event_window_expired",)),
    _definition("regime.filtered", "Regime Filtered Strategy", "regime",
        ("cross_market_regime", "price_trend", "volatility"),
        ("regime_compatible", "trend_aligned"), ("regime_changed",),
        ("regime_invalidated", "time_exit")),
)

_REGISTRY = {item.strategy_id: item for item in STRATEGY_REGISTRY}


def get_strategy(strategy_id: str) -> StrategyDefinition:
    if not isinstance(strategy_id, str) or strategy_id not in _REGISTRY:
        raise StrategyContractError("strategy_unknown")
    return _REGISTRY[strategy_id]


def evaluate_strategy(
    strategy_id: str,
    school: OwnerSchoolResult,
    conditions: tuple[StrategyConditionEvidence, ...] | list[StrategyConditionEvidence],
    *,
    as_of: datetime,
) -> StrategyEvaluation:
    """Evaluate supplied condition evidence; never manufacture a signal or risk policy."""
    definition = get_strategy(strategy_id)
    if not isinstance(school, OwnerSchoolResult):
        raise StrategyContractError("owner_school_result_required")
    if not isinstance(conditions, (tuple, list)):
        raise StrategyContractError("strategy_conditions_invalid")
    if not isinstance(as_of, datetime) or as_of.tzinfo is None or as_of.utcoffset() is None:
        raise StrategyContractError("as_of_must_be_timezone_aware")
    instant = as_of.astimezone(timezone.utc)
    if school.as_of > instant:
        raise StrategyContractError("school_result_from_future")
    if school.market_id.strip() == "" or school.timeframe not in definition.allowed_timeframes:
        raise StrategyContractError("strategy_market_or_timeframe_not_allowed")

    by_id: dict[str, StrategyConditionEvidence] = {}
    seen_evidence: set[str] = set()
    evidence_ids: list[str] = list(school.evidence_ids)
    source_ids: list[str] = list(school.source_ids)
    for item in conditions:
        if not isinstance(item, StrategyConditionEvidence):
            raise StrategyContractError("strategy_condition_item_invalid")
        if item.condition_id in by_id:
            raise StrategyContractError("strategy_condition_duplicate")
        if item.state not in {"SATISFIED", "NOT_SATISFIED", "UNKNOWN"}:
            raise StrategyContractError("strategy_condition_state_invalid")
        if not item.condition_id.strip() or not item.explanation.strip():
            raise StrategyContractError("strategy_condition_identity_invalid")
        if not item.evidence_ids or not item.source_ids:
            raise StrategyContractError("strategy_condition_lineage_required")
        if not isinstance(item.observed_at, datetime) or item.observed_at.tzinfo is None or item.observed_at.utcoffset() is None:
            raise StrategyContractError("strategy_condition_timestamp_invalid")
        if isinstance(item.max_age_seconds, bool) or not isinstance(item.max_age_seconds, int) or item.max_age_seconds <= 0:
            raise StrategyContractError("strategy_condition_max_age_invalid")
        stamp = item.observed_at.astimezone(timezone.utc)
        if stamp > instant:
            raise StrategyContractError("strategy_condition_from_future")
        if stamp > school.as_of:
            raise StrategyContractError("strategy_condition_after_school_as_of")
        for evidence_id in item.evidence_ids:
            if evidence_id in seen_evidence:
                raise StrategyContractError("strategy_evidence_duplicate")
            seen_evidence.add(evidence_id)
            evidence_ids.append(evidence_id)
        source_ids.extend(item.source_ids)
        by_id[item.condition_id] = item

    required_ids = set(definition.entry_condition_ids + definition.invalidation_condition_ids + definition.exit_condition_ids)
    if set(by_id) - required_ids:
        raise StrategyContractError("strategy_condition_not_in_definition")
    missing = required_ids - set(by_id)
    entries = tuple((key, by_id[key].state) for key in definition.entry_condition_ids if key in by_id)
    invalidations = tuple((key, by_id[key].state) for key in definition.invalidation_condition_ids if key in by_id)
    exits = tuple((key, by_id[key].state) for key in definition.exit_condition_ids if key in by_id)

    limitations: list[str] = ["research_only_no_order_execution", "no_probability_or_return_claim"]
    if not set(definition.required_families).issubset({x[0] for x in school.family_findings if x[1] == "READY"}):
        limitations.append("required_school_families_not_ready")
    if school.status == "CONFLICTED":
        state: StrategyState = "CONFLICTED"
    elif school.status in {"BLOCKED", "ERROR"}:
        state = "BLOCKED_INPUT" if school.status == "BLOCKED" else "ERROR"
    elif school.status != "READY" or missing or any(v.state == "UNKNOWN" for v in by_id.values()):
        state = "BLOCKED_INPUT"
    elif any((instant - by_id[key].observed_at.astimezone(timezone.utc)).total_seconds() > by_id[key].max_age_seconds for key in by_id):
        state = "STALE"
    elif any(by_id[key].state == "SATISFIED" for key in definition.invalidation_condition_ids):
        state = "NO_SETUP"
    elif not all(by_id[key].state == "SATISFIED" for key in definition.entry_condition_ids):
        state = "NO_SETUP"
    else:
        # A policy reference string is not proof of owner approval; no strategy may
        # become READY until a separately verified risk-policy contract is wired.
        state = "BLOCKED_POLICY_REQUIRED"
        limitations.append("owner_approved_risk_policy_not_integrated")
    return StrategyEvaluation(
        definition.strategy_id, definition.version, school.market_id, school.timeframe,
        instant, state, entries, invalidations, exits,
        tuple(dict.fromkeys(evidence_ids)), tuple(dict.fromkeys(source_ids)),
        None,
        tuple(limitations),
    )
