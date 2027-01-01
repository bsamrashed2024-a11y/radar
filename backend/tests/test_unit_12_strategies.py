from datetime import datetime, timedelta, timezone

import pytest

from radar.analytics.owner_school import (
    CORE_FAMILIES, OwnerSchoolResult, SchoolFamilyEvidence, evaluate_owner_school,
)
from radar.analytics.strategies import (
    STRATEGY_REGISTRY, StrategyConditionEvidence, StrategyContractError,
    evaluate_strategy,
)

AS_OF = datetime(2026, 1, 1, 0, 5, tzinfo=timezone.utc)


def ready_school():
    evidence = [
        SchoolFamilyEvidence(
            family_id=family, market_id="BTC-USDT", timeframe="5m",
            status="READY", evidence_ids=(f"ev:{family}",), source_ids=(f"src:{family}",),
            correlation_group=f"group:{family}", observed_at=AS_OF-timedelta(seconds=5),
            max_age_seconds=60, finding=f"{family} deterministic fixture",
        )
        for family in sorted(CORE_FAMILIES)
    ]
    evidence.extend([
        SchoolFamilyEvidence(
            family_id="cross_market_regime", market_id="BTC-USDT", timeframe="5m",
            status="READY", evidence_ids=("ev:regime",), source_ids=("src:regime",),
            correlation_group="group:regime", observed_at=AS_OF-timedelta(seconds=5),
            max_age_seconds=60, finding="regime fixture",
        ),
        SchoolFamilyEvidence(
            family_id="macro_events", market_id="BTC-USDT", timeframe="5m",
            status="READY", evidence_ids=("ev:macro",), source_ids=("src:macro",),
            correlation_group="group:macro", observed_at=AS_OF-timedelta(seconds=5),
            max_age_seconds=60, finding="macro fixture",
        ),
        SchoolFamilyEvidence(
            family_id="sentiment_news", market_id="BTC-USDT", timeframe="5m",
            status="READY", evidence_ids=("ev:news",), source_ids=("src:news",),
            correlation_group="group:news", observed_at=AS_OF-timedelta(seconds=5),
            max_age_seconds=60, finding="news fixture",
        ),
    ])
    return evaluate_owner_school(evidence, market_id="BTC-USDT", timeframe="5m", as_of=AS_OF)


def conditions_for(strategy_id, entry="SATISFIED", invalidation="NOT_SATISFIED"):
    from radar.analytics.strategies import get_strategy
    definition = get_strategy(strategy_id)
    result = []
    for key in definition.entry_condition_ids:
        result.append(StrategyConditionEvidence(key, entry, (f"evidence:{key}",), (f"source:{key}",), AS_OF, "fixture condition"))
    for key in definition.invalidation_condition_ids:
        result.append(StrategyConditionEvidence(key, invalidation, (f"evidence:{key}",), (f"source:{key}",), AS_OF, "fixture invalidation"))
    for key in definition.exit_condition_ids:
        result.append(StrategyConditionEvidence(key, "NOT_SATISFIED", (f"evidence:{key}",), (f"source:{key}",), AS_OF, "fixture exit"))
    return tuple(result)


def test_registry_has_twelve_distinct_strategy_families():
    assert len(STRATEGY_REGISTRY) == 12
    assert len({item.strategy_id for item in STRATEGY_REGISTRY}) == 12
    assert all(item.version == "1.0.0" for item in STRATEGY_REGISTRY)


@pytest.mark.parametrize("strategy_id", [item.strategy_id for item in STRATEGY_REGISTRY])
def test_entry_without_approved_risk_policy_is_blocked(strategy_id):
    result = evaluate_strategy(strategy_id, ready_school(), conditions_for(strategy_id), as_of=AS_OF)
    assert result.state == "BLOCKED_POLICY_REQUIRED"
    assert result.risk_policy_id is None
    assert "approved_risk_policy_missing" in result.limitations


def test_unsatisfied_entry_is_no_setup_not_a_trade_signal():
    result = evaluate_strategy(
        "trend.following", ready_school(), conditions_for("trend.following", entry="NOT_SATISFIED"),
        as_of=AS_OF, risk_policy_id="risk-policy-approved-v1",
    )
    assert result.state == "NO_SETUP"


def test_satisfied_invalidation_blocks_setup():
    result = evaluate_strategy(
        "trend.following", ready_school(), conditions_for("trend.following", invalidation="SATISFIED"),
        as_of=AS_OF, risk_policy_id="risk-policy-approved-v1",
    )
    assert result.state == "NO_SETUP"


def test_partial_school_never_becomes_ready_strategy():
    school = ready_school()
    partial = OwnerSchoolResult(
        school.school_id, school.version, school.market_id, school.timeframe, school.as_of,
        "PARTIAL", school.family_findings, school.evidence_ids, school.source_ids,
        school.challenge_flags, school.blocking_reasons, ("onchain_whales",), school.independence_groups,
    )
    result = evaluate_strategy(
        "trend.following", partial, conditions_for("trend.following"),
        as_of=AS_OF, risk_policy_id="risk-policy-approved-v1",
    )
    assert result.state == "BLOCKED_INPUT"


def test_duplicate_and_future_condition_evidence_fail_closed():
    condition = conditions_for("trend.following")[0]
    with pytest.raises(StrategyContractError, match="duplicate"):
        evaluate_strategy(
            "trend.following", ready_school(), (condition, condition),
            as_of=AS_OF, risk_policy_id="risk-policy-approved-v1",
        )
    future = StrategyConditionEvidence(
        condition.condition_id, condition.state, condition.evidence_ids, condition.source_ids,
        AS_OF+timedelta(seconds=1), condition.explanation,
    )
    with pytest.raises(StrategyContractError, match="future"):
        evaluate_strategy(
            "trend.following", ready_school(), (future,), as_of=AS_OF,
            risk_policy_id="risk-policy-approved-v1",
        )
