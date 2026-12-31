from datetime import datetime, timedelta, timezone

import pytest

from radar.analytics.owner_school import (
    BLOCKING_CHALLENGES, CORE_FAMILIES, FAMILY_IDS, OWNER_SCHOOL_ID,
    OWNER_SCHOOL_DISPLAY_NAME, OWNER_STRATEGY_ID, OWNER_STRATEGY_STATUS,
    SchoolFamilyEvidence, evaluate_owner_school,
)
from radar.analytics.schools import SchoolContractError

NOW = datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc)


def family(family_id, **changes):
    values = dict(
        family_id=family_id, market_id="BTC-USDT", timeframe="5m",
        status="READY", evidence_ids=(f"ev-{family_id}",),
        source_ids=(f"src-{family_id}",), correlation_group=f"group-{family_id}",
        observed_at=NOW, max_age_seconds=300, finding=f"finding:{family_id}",
        challenge_flags=(), requires_closed_candle=False, candle_closed=True,
    )
    values.update(changes)
    return SchoolFamilyEvidence(**values)


def core():
    return [family(name) for name in sorted(CORE_FAMILIES)]


def test_owner_school_has_stable_identity_and_all_twelve_evidence_families():
    assert OWNER_SCHOOL_ID == "owner.integrated_radar"
    assert OWNER_SCHOOL_DISPLAY_NAME == "BSAM ALARYQY"
    assert OWNER_STRATEGY_ID == "bsam.alaryqy.strategy"
    assert OWNER_STRATEGY_STATUS == "RESEARCH_ONLY"
    assert len(FAMILY_IDS) == 12
    assert CORE_FAMILIES.issubset(set(FAMILY_IDS))


def test_all_core_families_ready_produces_ready_without_forecast():
    result = evaluate_owner_school(core(), market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    assert result.status == "READY"
    assert len(result.family_findings) == len(CORE_FAMILIES)
    assert result.school_id == OWNER_SCHOOL_ID
    assert not hasattr(result, "probability")
    assert not hasattr(result, "recommendation")


def test_missing_core_family_blocks_instead_of_assuming_neutral():
    result = evaluate_owner_school(core()[:-1], market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    assert result.status == "BLOCKED"
    assert "core_families_missing" in result.blocking_reasons


def test_optional_context_families_are_preserved_without_faking_availability():
    result = evaluate_owner_school(core() + [family("onchain_whales", status="UNVERIFIED")],
                                   market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    assert result.status == "PARTIAL"
    assert "onchain_whales" in result.unavailable_families


@pytest.mark.parametrize("flag", sorted(BLOCKING_CHALLENGES))
def test_blocking_integrity_and_market_risk_challenges_block_school(flag):
    evidence = core()
    evidence[0] = family(evidence[0].family_id, challenge_flags=(flag,))
    result = evaluate_owner_school(evidence, market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    assert result.status == "BLOCKED"
    assert flag in result.challenge_flags


def test_non_blocking_challenge_is_visible_without_erasing_findings():
    evidence = core() + [family("derivatives", challenge_flags=("EXTREME_FUNDING",))]
    result = evaluate_owner_school(evidence, market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    assert result.status == "READY"
    assert "EXTREME_FUNDING" in result.challenge_flags


def test_future_or_stale_evidence_blocks():
    evidence = core()
    evidence[0] = family(evidence[0].family_id, observed_at=NOW + timedelta(seconds=1))
    result = evaluate_owner_school(evidence, market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    assert result.status == "BLOCKED"
    assert "future_family_evidence" in result.blocking_reasons


def test_required_closed_candle_must_be_closed():
    evidence = core()
    evidence[0] = family(evidence[0].family_id, requires_closed_candle=True, candle_closed=False)
    result = evaluate_owner_school(evidence, market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    assert result.status == "BLOCKED"


def test_duplicate_evidence_across_families_is_conflicted():
    evidence = core()
    evidence[1] = family(evidence[1].family_id, evidence_ids=evidence[0].evidence_ids)
    result = evaluate_owner_school(evidence, market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    assert result.status == "CONFLICTED"
    assert "duplicate_evidence_id" in result.blocking_reasons


def test_mismatched_market_or_timeframe_is_not_combined():
    evidence = core()
    evidence[0] = family(evidence[0].family_id, market_id="ETH-USDT")
    result = evaluate_owner_school(evidence, market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    assert result.status == "BLOCKED"


def test_source_correlation_groups_are_preserved_not_counted_as_independent():
    evidence = core()
    evidence[0] = family(evidence[0].family_id, source_ids=("shared-provider",),
                         correlation_group="same-underlying-feed")
    evidence[1] = family(evidence[1].family_id, source_ids=("shared-provider",),
                         correlation_group="same-underlying-feed")
    result = evaluate_owner_school(evidence, market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    group = dict(result.independence_groups)["same-underlying-feed"]
    assert group == ("shared-provider",)


def test_unknown_family_or_challenge_fails_closed():
    with pytest.raises(SchoolContractError, match="owner_school_family_unknown"):
        evaluate_owner_school([family("mystery")], market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    with pytest.raises(SchoolContractError, match="owner_school_challenge_unknown"):
        evaluate_owner_school(core() + [family("derivatives", challenge_flags=("BUY_NOW",))],
                              market_id="BTC-USDT", timeframe="5m", as_of=NOW)


def test_conflicting_upstream_findings_remain_separate():
    evidence = core() + [
        family("derivatives", finding="funding_extreme_positive"),
        family("sentiment_news", finding="sentiment_negative"),
    ]
    result = evaluate_owner_school(evidence, market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    findings = {item[0]: item[2] for item in result.family_findings}
    assert findings["derivatives"] == "funding_extreme_positive"
    assert findings["sentiment_news"] == "sentiment_negative"


def test_malformed_family_identity_and_lineage_fail_closed():
    with pytest.raises(SchoolContractError, match="owner_school_evidence_identity_invalid"):
        evaluate_owner_school(core()[:1] + [family("derivatives", market_id=None)],
                              market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    with pytest.raises(SchoolContractError, match="owner_school_lineage_invalid"):
        evaluate_owner_school(core()[:1] + [family("derivatives", evidence_ids=("ok", 7))],
                              market_id="BTC-USDT", timeframe="5m", as_of=NOW)


def test_malformed_status_and_challenge_types_fail_closed():
    with pytest.raises(SchoolContractError, match="owner_school_family_status_unknown"):
        evaluate_owner_school(core()[:1] + [family("derivatives", status=[])],
                              market_id="BTC-USDT", timeframe="5m", as_of=NOW)
    with pytest.raises(SchoolContractError, match="owner_school_challenge_unknown"):
        evaluate_owner_school(core()[:1] + [family("derivatives", challenge_flags=([],))],
                              market_id="BTC-USDT", timeframe="5m", as_of=NOW)
