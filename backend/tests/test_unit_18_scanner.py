from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from radar.analytics.owner_school import CORE_FAMILIES, SchoolFamilyEvidence, evaluate_owner_school
from radar.analytics.scoring import FamilyScoreEvidence, ResearchScoringProfile
from radar.analytics.strategies import StrategyConditionEvidence, get_strategy
from radar.scanner.opportunities import ScanTarget, ScannerContractError, scan_opportunities

AS_OF = datetime(2026, 1, 1, 0, 10, tzinfo=timezone.utc)


def school_for(market="BTC-USDT", partial=False):
    evidence = [
        SchoolFamilyEvidence(
            family_id=family, market_id=market, timeframe="5m", status=("UNVERIFIED" if partial and family == "momentum" else "READY"),
            evidence_ids=(f"evidence:{market}:{family}",), source_ids=(f"source:{market}:{family}",),
            correlation_group=f"group:{family}", observed_at=AS_OF-timedelta(seconds=5),
            max_age_seconds=60, finding="deterministic fixture",
        )
        for family in sorted(CORE_FAMILIES)
    ]
    if not partial:
        evidence.append(SchoolFamilyEvidence(
            family_id="macro_events", market_id=market, timeframe="5m", status="READY",
            evidence_ids=(f"evidence:{market}:macro",), source_ids=(f"source:{market}:macro",),
            correlation_group="macro", observed_at=AS_OF-timedelta(seconds=5),
            max_age_seconds=60, finding="no verified event blocker",
        ))
    return evaluate_owner_school(evidence, market_id=market, timeframe="5m", as_of=AS_OF)


def target(market, strategy_id="trend.following", partial=False):
    definition = get_strategy(strategy_id)
    conditions = []
    for condition_id in (*definition.entry_condition_ids, *definition.invalidation_condition_ids, *definition.exit_condition_ids):
        state = "SATISFIED" if condition_id in definition.entry_condition_ids else "NOT_SATISFIED"
        conditions.append(StrategyConditionEvidence(
            condition_id, state, (f"ev:{market}:{condition_id}",), (f"src:{market}:{condition_id}",),
            AS_OF, "fixture condition", 60,
        ))
    return ScanTarget(market, strategy_id, school_for(market, partial), tuple(conditions))


def test_scanner_preserves_strategy_policy_gate_and_deterministic_order():
    result = scan_opportunities([target("ETH-USDT", partial=True), target("BTC-USDT")], as_of=AS_OF)
    assert result.status == "COMPLETED_WITH_BLOCKED_OR_NO_SETUP"
    assert result.target_count == 2
    assert [item.market_id for item in result.evaluations] == ["BTC-USDT", "ETH-USDT"]
    assert result.eligible_count == 0
    assert dict(result.state_counts) == {"BLOCKED_INPUT": 1, "BLOCKED_POLICY_REQUIRED": 1}
    assert "owner_approved_risk_policy_not_integrated" in result.limitations


def test_scanner_never_upgrades_partial_school():
    result = scan_opportunities([target("BTC-USDT", partial=True)], as_of=AS_OF)
    assert result.evaluations[0].state == "BLOCKED_INPUT"
    assert result.eligible_count == 0


def test_scanner_rejects_duplicate_targets_and_unbounded_batches():
    item = target("BTC-USDT")
    with pytest.raises(ScannerContractError, match="duplicate"):
        scan_opportunities([item, item], as_of=AS_OF)
    with pytest.raises(ScannerContractError, match="limit"):
        scan_opportunities([item, target("ETH-USDT")], as_of=AS_OF, max_targets=1)


def test_scanner_empty_batch_is_explicit_and_deterministic():
    first = scan_opportunities([], as_of=AS_OF)
    second = scan_opportunities([], as_of=AS_OF)
    assert first.status == "EMPTY"
    assert first.target_count == 0
    assert first.scan_id == second.scan_id


def test_scanner_integrates_research_score_without_promoting_strategy_state():
    base = target("BTC-USDT")
    profile = ResearchScoringProfile(
        "research-v1", "1.0.0", "fixture-profile",
        (("price_trend", Decimal("0.6")), ("momentum", Decimal("0.4"))),
    )
    scores = (
        FamilyScoreEvidence("price_trend", Decimal("80"), "READY", AS_OF, 60,
            ("score:trend",), ("source:trend",), (), "BTC-USDT", "5m"),
        FamilyScoreEvidence("momentum", Decimal("60"), "READY", AS_OF, 60,
            ("score:momentum",), ("source:momentum",), (), "BTC-USDT", "5m"),
    )
    integrated = ScanTarget(
        base.market_id, base.strategy_id, base.school, base.conditions, profile, scores
    )
    result = scan_opportunities([integrated], as_of=AS_OF)
    assert result.research_scores[0].score == Decimal("72.00")
    assert result.research_scores[0].confidence_status == "UNCALIBRATED"
    assert result.research_scores[0].probability is None
    assert result.evaluations[0].state == "BLOCKED_POLICY_REQUIRED"
    assert result.eligible_count == 0
