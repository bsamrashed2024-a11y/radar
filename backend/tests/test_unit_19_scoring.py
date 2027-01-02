from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from radar.analytics.scoring import (
    FamilyScoreEvidence, ResearchScoringProfile, ScoringContractError,
    score_research_evidence, validate_profile,
)

AS_OF = datetime(2026, 1, 1, 0, 15, tzinfo=timezone.utc)


def profile():
    return ResearchScoringProfile(
        "research-profile-v1", "1.0.0", "owner-config:research-only",
        (("price_trend", Decimal("0.6")), ("momentum", Decimal("0.4"))),
    )


def family(family_id, score, status="READY", observed=AS_OF, flags=()):
    return FamilyScoreEvidence(
        family_id, Decimal(str(score)), status, observed, 60,
        (f"evidence:{family_id}",), (f"source:{family_id}",), tuple(flags), "BTC-USDT", "5m",
    )


def test_weighted_score_is_exact_and_never_claims_calibrated_confidence():
    result = score_research_evidence(
        profile(), [family("price_trend", 80), family("momentum", 60)],
        market_id="BTC-USDT", timeframe="5m", as_of=AS_OF,
    )
    assert result.status == "SCORED_RESEARCH_ONLY"
    assert result.score == Decimal("72.00")
    assert result.confidence_status == "UNCALIBRATED"
    assert result.probability is None
    assert "confidence_uncalibrated" in result.limitations


def test_missing_unverified_or_stale_required_family_never_gets_score():
    missing = score_research_evidence(
        profile(), [family("price_trend", 80)],
        market_id="BTC-USDT", timeframe="5m", as_of=AS_OF,
    )
    assert missing.status == "INSUFFICIENT_EVIDENCE"
    assert missing.score is None
    unverified = score_research_evidence(
        profile(), [family("price_trend", 80), family("momentum", 60, status="UNVERIFIED")],
        market_id="BTC-USDT", timeframe="5m", as_of=AS_OF,
    )
    assert unverified.status == "INSUFFICIENT_EVIDENCE"
    stale = score_research_evidence(
        profile(), [family("price_trend", 80), family("momentum", 60, observed=AS_OF-timedelta(minutes=5))],
        market_id="BTC-USDT", timeframe="5m", as_of=AS_OF,
    )
    assert stale.status == "STALE"
    assert stale.score is None


def test_blocking_challenge_and_conflict_prevent_score():
    blocked = score_research_evidence(
        profile(), [family("price_trend", 80, flags=("ORDERBOOK_SPOOFING_SUSPECTED",)), family("momentum", 60)],
        market_id="BTC-USDT", timeframe="5m", as_of=AS_OF,
    )
    assert blocked.status == "BLOCKED"
    assert blocked.score is None
    conflict = score_research_evidence(
        profile(), [family("price_trend", 80), family("momentum", 60, status="CONFLICTED")],
        market_id="BTC-USDT", timeframe="5m", as_of=AS_OF,
    )
    assert conflict.status == "CONFLICTED"
    assert conflict.score is None


def test_profile_requires_explicit_normalized_weights_and_valid_families():
    with pytest.raises(ScoringContractError, match="sum"):
        validate_profile(ResearchScoringProfile("bad", "1", "ref", (("price_trend", Decimal("0.7")),)))
    with pytest.raises(ScoringContractError, match="duplicate"):
        validate_profile(ResearchScoringProfile("bad", "1", "ref", (("price_trend", Decimal("0.5")), ("price_trend", Decimal("0.5")))))
    with pytest.raises(ScoringContractError, match="unknown"):
        validate_profile(ResearchScoringProfile("bad", "1", "ref", (("unknown", Decimal("1")),)))


def test_duplicate_evidence_and_future_observations_fail_closed():
    with pytest.raises(ScoringContractError, match="duplicate"):
        score_research_evidence(
            profile(), [family("price_trend", 80), FamilyScoreEvidence(
                "momentum", Decimal("60"), "READY", AS_OF, 60,
                ("evidence:price_trend",), ("source:momentum",), (), "BTC-USDT", "5m",
            )],
            market_id="BTC-USDT", timeframe="5m", as_of=AS_OF,
        )
    with pytest.raises(ScoringContractError, match="future"):
        score_research_evidence(
            profile(), [family("price_trend", 80), family("momentum", 60, observed=AS_OF+timedelta(seconds=1))],
            market_id="BTC-USDT", timeframe="5m", as_of=AS_OF,
        )


def test_cross_market_or_timeframe_evidence_is_rejected():
    wrong_market = FamilyScoreEvidence(
        "price_trend", Decimal("80"), "READY", AS_OF, 60,
        ("evidence:wrong-market",), ("source:wrong-market",), (), "ETH-USDT", "5m",
    )
    with pytest.raises(ScoringContractError, match="market_or_timeframe"):
        score_research_evidence(
            profile(), [wrong_market, family("momentum", 60)],
            market_id="BTC-USDT", timeframe="5m", as_of=AS_OF,
        )
