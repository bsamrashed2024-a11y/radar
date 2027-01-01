from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from radar.analytics.schools import (
    SchoolContractError, SchoolDefinition, SchoolEvidence, evaluate_school_inputs,
)

UTC = timezone.utc
NOW = datetime(2026, 12, 31, 8, 0, tzinfo=UTC)


def definition():
    return SchoolDefinition(
        school_id="trend.sma_alignment",
        version="1.0.0",
        name="SMA alignment contract",
        family="trend",
        required_indicators=("sma", "ema"),
        allowed_timeframes=("5m", "1h"),
        max_age_seconds=600,
    )


def evidence(indicator_id, **changes):
    item = SchoolEvidence(
        evidence_id=f"ev-{indicator_id}",
        indicator_id=indicator_id,
        market_id="BTC-USDT",
        timeframe="5m",
        status="READY",
        evaluated_at=NOW - timedelta(seconds=30),
        candle_closed=True,
    )
    return replace(item, **changes)


def test_complete_current_closed_evidence_is_eligible():
    result = evaluate_school_inputs(
        definition(), [evidence("sma"), evidence("ema")],
        market_id="BTC-USDT", timeframe="5m", as_of=NOW,
    )
    assert result.status == "READY"
    assert result.evidence_ids == ("ev-sma", "ev-ema")


def test_missing_required_evidence_fails_closed():
    result = evaluate_school_inputs(
        definition(), [evidence("sma")],
        market_id="BTC-USDT", timeframe="5m", as_of=NOW,
    )
    assert result.status == "INSUFFICIENT_HISTORY"
    assert "required_evidence_missing" in result.reasons


def test_future_or_stale_evidence_is_not_eligible():
    future = evidence("sma", evaluated_at=NOW + timedelta(seconds=1))
    stale = evidence("ema", evaluated_at=NOW - timedelta(hours=1))
    result = evaluate_school_inputs(
        definition(), [future, stale],
        market_id="BTC-USDT", timeframe="5m", as_of=NOW,
    )
    assert result.status == "STALE"
    assert "future_evidence" in result.reasons
    assert "stale_evidence" in result.reasons


def test_open_candle_and_unverified_indicator_do_not_become_ready():
    result = evaluate_school_inputs(
        definition(),
        [evidence("sma", candle_closed=False), evidence("ema", status="UNVERIFIED")],
        market_id="BTC-USDT", timeframe="5m", as_of=NOW,
    )
    assert result.status == "UNVERIFIED"


def test_duplicate_or_cross_market_evidence_is_conflicted():
    result = evaluate_school_inputs(
        definition(),
        [evidence("sma"), evidence("sma", evidence_id="duplicate"),
         evidence("ema", market_id="ETH-USDT")],
        market_id="BTC-USDT", timeframe="5m", as_of=NOW,
    )
    assert result.status == "CONFLICTED"
    assert "duplicate_indicator_evidence" in result.reasons
    assert "evidence_identity_mismatch" in result.reasons


def test_naive_as_of_is_rejected():
    with pytest.raises(SchoolContractError, match="timezone_aware"):
        evaluate_school_inputs(
            definition(), [evidence("sma"), evidence("ema")],
            market_id="BTC-USDT", timeframe="5m", as_of=NOW.replace(tzinfo=None),
        )


def test_disallowed_timeframe_is_not_applicable():
    result = evaluate_school_inputs(
        definition(), [evidence("sma"), evidence("ema")],
        market_id="BTC-USDT", timeframe="1m", as_of=NOW,
    )
    assert result.status == "NOT_APPLICABLE"


def test_invalid_definition_is_rejected():
    with pytest.raises(SchoolContractError, match="required_indicators_invalid"):
        SchoolDefinition("bad", "1", "Bad", "trend", (), ("5m",), 60)



def test_duplicate_evidence_id_across_indicators_is_conflicted():
    result = evaluate_school_inputs(
        definition(),
        [evidence("sma", evidence_id="shared"), evidence("ema", evidence_id="shared")],
        market_id="BTC-USDT", timeframe="5m", as_of=NOW,
    )
    assert result.status == "CONFLICTED"
    assert "duplicate_evidence_id" in result.reasons


def test_invalid_evidence_item_and_collection_are_rejected():
    with pytest.raises(SchoolContractError, match="evidence_collection_invalid"):
        evaluate_school_inputs(
            definition(), "not-a-collection",
            market_id="BTC-USDT", timeframe="5m", as_of=NOW,
        )
    with pytest.raises(SchoolContractError, match="evidence_item_invalid"):
        evaluate_school_inputs(
            definition(), [object()],
            market_id="BTC-USDT", timeframe="5m", as_of=NOW,
        )


def test_invalid_evidence_identity_and_flags_are_rejected():
    with pytest.raises(SchoolContractError, match="evidence_identity_incomplete"):
        evaluate_school_inputs(
            definition(), [evidence("sma", evidence_id=" ")],
            market_id="BTC-USDT", timeframe="5m", as_of=NOW,
        )
    with pytest.raises(SchoolContractError, match="evidence_flags_invalid"):
        evaluate_school_inputs(
            definition(), [evidence("sma", candle_closed=1)],
            market_id="BTC-USDT", timeframe="5m", as_of=NOW,
        )


def test_definition_rejects_non_integer_age_and_non_boolean_policy():
    with pytest.raises(SchoolContractError, match="school_max_age_invalid"):
        SchoolDefinition("x", "1", "X", "trend", ("sma",), ("5m",), 1.5)
    with pytest.raises(SchoolContractError, match="school_closed_candle_policy_invalid"):
        SchoolDefinition("x", "1", "X", "trend", ("sma",), ("5m",), 60, 1)



def test_unknown_evidence_status_is_unverified_not_ready():
    result = evaluate_school_inputs(
        definition(),
        [evidence("sma", status="READY-ish"), evidence("ema")],
        market_id="BTC-USDT", timeframe="5m", as_of=NOW,
    )
    assert result.status == "UNVERIFIED"
    assert "evidence_status_unknown" in result.reasons


@pytest.mark.parametrize("market_id,timeframe", [("", "5m"), ("BTC-USDT", ""), (" ", "5m")])
def test_blank_market_or_timeframe_is_rejected(market_id, timeframe):
    with pytest.raises(SchoolContractError, match="market_or_timeframe_invalid"):
        evaluate_school_inputs(
            definition(), [evidence("sma"), evidence("ema")],
            market_id=market_id, timeframe=timeframe, as_of=NOW,
        )


def test_known_non_ready_status_is_unverified():
    result = evaluate_school_inputs(
        definition(),
        [evidence("sma", status="MISSING"), evidence("ema")],
        market_id="BTC-USDT", timeframe="5m", as_of=NOW,
    )
    assert result.status == "UNVERIFIED"
    assert "evidence_unverified" in result.reasons

def test_error_evidence_preserves_explicit_error_state():
    result = evaluate_school_inputs(
        definition(),
        [evidence("sma", status="ERROR"), evidence("ema")],
        market_id="BTC-USDT", timeframe="5m", as_of=NOW,
    )
    assert result.status == "ERROR"
    assert "evidence_error" in result.reasons


def test_malformed_selected_evidence_timestamp_is_rejected():
    with pytest.raises(SchoolContractError, match="evidence_evaluated_at_must_be_timezone_aware"):
        evaluate_school_inputs(
            definition(),
            [evidence("sma", evaluated_at=None), evidence("ema")],
            market_id="BTC-USDT", timeframe="5m", as_of=NOW,
        )

def test_evidence_from_another_timeframe_is_conflicted():
    result = evaluate_school_inputs(
        definition(),
        [evidence("sma", timeframe="1h"), evidence("ema")],
        market_id="BTC-USDT", timeframe="5m", as_of=NOW,
    )
    assert result.status == "CONFLICTED"
    assert "evidence_identity_mismatch" in result.reasons


def test_ready_status_without_a_value_is_unverified():
    result = evaluate_school_inputs(
        definition(),
        [evidence("sma", value_present=False), evidence("ema")],
        market_id="BTC-USDT", timeframe="5m", as_of=NOW,
    )
    assert result.status == "UNVERIFIED"
    assert "evidence_unverified" in result.reasons
