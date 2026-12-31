from decimal import Decimal

import pytest

from radar.analytics.school_signals import (
    SCHOOL_RULES, SchoolSignalError, evaluate_school_signal,
)


def test_catalog_contains_eleven_distinct_versioned_rules():
    ids = [rule.school_id for rule in SCHOOL_RULES]
    assert len(ids) == 11
    assert len(set(ids)) == 11
    assert all(rule.version and rule.required_values for rule in SCHOOL_RULES)


@pytest.mark.parametrize(("values", "expected"), [
    ({"ema_fast": "12", "ema_slow": "10", "close": "13"}, "BULLISH_ALIGNMENT"),
    ({"ema_fast": "8", "ema_slow": "10", "close": "7"}, "BEARISH_ALIGNMENT"),
    ({"ema_fast": "11", "ema_slow": "10", "close": "9"}, "MIXED_ALIGNMENT"),
])
def test_ema_alignment_is_categorical_and_explainable(values, expected):
    result = evaluate_school_signal("trend.ema_alignment", values)
    assert result.finding == expected
    assert result.status == "READY"
    assert result.reasons


@pytest.mark.parametrize(("rsi", "expected"), [
    ("75", "OVERBOUGHT_ZONE"), ("25", "OVERSOLD_ZONE"),
    ("60", "POSITIVE_MOMENTUM"), ("40", "NEGATIVE_MOMENTUM"),
    ("50", "NEUTRAL_MOMENTUM"),
])
def test_rsi_regimes(rsi, expected):
    assert evaluate_school_signal("momentum.rsi_regime", {"rsi": rsi}).finding == expected


def test_rsi_out_of_range_is_rejected():
    with pytest.raises(SchoolSignalError, match="rsi_out_of_range"):
        evaluate_school_signal("momentum.rsi_regime", {"rsi": "101"})


@pytest.mark.parametrize(("values", "expected"), [
    ({"macd": "3", "signal": "2", "histogram": "1"}, "BULLISH_MOMENTUM"),
    ({"macd": "1", "signal": "2", "histogram": "-1"}, "BEARISH_MOMENTUM"),
    ({"macd": "3", "signal": "2", "histogram": "-1"}, "MIXED_MOMENTUM"),
])
def test_macd_requires_line_and_histogram_confirmation(values, expected):
    assert evaluate_school_signal("momentum.macd_state", values).finding == expected


@pytest.mark.parametrize(("close", "expected"), [
    ("13", "ABOVE_UPPER_BAND"), ("7", "BELOW_LOWER_BAND"),
    ("11", "UPPER_HALF"), ("9", "LOWER_HALF"), ("10", "AT_MIDDLE_BAND"),
])
def test_bollinger_position_and_band_edges(close, expected):
    values = {"close": close, "upper": "12", "middle": "10", "lower": "8"}
    assert evaluate_school_signal("volatility.bollinger_position", values).finding == expected


def test_bollinger_invalid_band_order_is_rejected():
    with pytest.raises(SchoolSignalError, match="bollinger_band_order_invalid"):
        evaluate_school_signal("volatility.bollinger_position",
                               {"close": "10", "upper": "8", "middle": "10", "lower": "12"})


@pytest.mark.parametrize(("atr", "close", "expected"), [
    ("6", "100", "HIGH_RELATIVE_ATR"),
    ("3", "100", "MODERATE_RELATIVE_ATR"),
    ("1", "100", "LOW_RELATIVE_ATR"),
])
def test_atr_relative_volatility_buckets(atr, close, expected):
    assert evaluate_school_signal("volatility.atr_regime",
                                  {"atr": atr, "close": close}).finding == expected


def test_missing_or_non_finite_values_fail_closed():
    with pytest.raises(SchoolSignalError, match="required_value_missing"):
        evaluate_school_signal("trend.ema_alignment", {"ema_fast": "2"})
    with pytest.raises(SchoolSignalError, match="value_non_finite"):
        evaluate_school_signal("momentum.rsi_regime", {"rsi": "NaN"})


def test_non_ready_evidence_blocks_semantic_evaluation():
    result = evaluate_school_signal("trend.ema_alignment", {}, input_status="STALE")
    assert result.status == "BLOCKED"
    assert result.finding == "UNAVAILABLE"
    assert result.observed_values == ()


def test_unknown_school_is_rejected():
    with pytest.raises(SchoolSignalError, match="unknown_school_id"):
        evaluate_school_signal("trend.magic", {})
