from decimal import Decimal

import pytest

from radar.analytics.school_signals import (
    SCHOOL_RULES, SchoolSignalError, evaluate_school_signal as _evaluate_school_signal,
)


def evaluate_school_signal(*args, **kwargs):
    kwargs.setdefault("input_status", "READY")
    return _evaluate_school_signal(*args, **kwargs)


def test_school_signal_defaults_to_unverified_without_gate_result():
    result = _evaluate_school_signal("trend.ema_alignment", {
        "ema_fast": "12", "ema_slow": "10", "close": "13",
    })
    assert result.status == "BLOCKED"
    assert result.finding == "UNAVAILABLE"


def test_catalog_contains_fifty_one_distinct_versioned_rules():
    ids = [rule.school_id for rule in SCHOOL_RULES]
    assert len(ids) == 51
    assert len(set(ids)) == 51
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


@pytest.mark.parametrize(("values", "expected"), [
    ({"close": "15", "span_a": "12", "span_b": "10"}, "ABOVE_CLOUD"),
    ({"close": "7", "span_a": "12", "span_b": "10"}, "BELOW_CLOUD"),
    ({"close": "11", "span_a": "12", "span_b": "10"}, "INSIDE_CLOUD"),
])
def test_ichimoku_cloud_position(values, expected):
    assert evaluate_school_signal("trend.ichimoku_cloud_position", values).finding == expected


@pytest.mark.parametrize(("values", "expected"), [
    ({"tenkan": "12", "kijun": "10"}, "CONVERSION_ABOVE_BASE"),
    ({"tenkan": "8", "kijun": "10"}, "CONVERSION_BELOW_BASE"),
    ({"tenkan": "10", "kijun": "10"}, "CONVERSION_BASE_EQUAL"),
])
def test_ichimoku_conversion_base_relationship(values, expected):
    assert evaluate_school_signal("trend.ichimoku_conversion_base", values).finding == expected


@pytest.mark.parametrize(("values", "expected"), [
    ({"percent_k": "90", "percent_d": "70"}, "OVERBOUGHT_ZONE"),
    ({"percent_k": "10", "percent_d": "30"}, "OVERSOLD_ZONE"),
    ({"percent_k": "60", "percent_d": "50"}, "POSITIVE_MOMENTUM"),
    ({"percent_k": "40", "percent_d": "50"}, "NEGATIVE_MOMENTUM"),
    ({"percent_k": "50", "percent_d": "50"}, "NEUTRAL_MOMENTUM"),
])
def test_stoch_rsi_regimes(values, expected):
    assert evaluate_school_signal("momentum.stoch_rsi_regime", values).finding == expected


@pytest.mark.parametrize(("mfi", "expected"), [
    ("90", "OVERBOUGHT_FLOW_ZONE"), ("10", "OVERSOLD_FLOW_ZONE"),
    ("60", "POSITIVE_MONEY_FLOW"), ("40", "NEGATIVE_MONEY_FLOW"),
    ("50", "NEUTRAL_MONEY_FLOW"),
])
def test_mfi_flow_regimes(mfi, expected):
    assert evaluate_school_signal("volume.mfi_regime", {"mfi": mfi}).finding == expected


@pytest.mark.parametrize(("cmf", "expected"), [
    ("0.2", "POSITIVE_MONEY_FLOW"), ("-0.2", "NEGATIVE_MONEY_FLOW"),
    ("0", "BALANCED_MONEY_FLOW"),
])
def test_cmf_flow_sign(cmf, expected):
    assert evaluate_school_signal("volume.cmf_flow", {"cmf": cmf}).finding == expected


@pytest.mark.parametrize(("values", "expected"), [
    ({"close": "12", "vwap": "10"}, "ABOVE_SESSION_VWAP"),
    ({"close": "8", "vwap": "10"}, "BELOW_SESSION_VWAP"),
    ({"close": "10", "vwap": "10"}, "AT_SESSION_VWAP"),
])
def test_vwap_position(values, expected):
    assert evaluate_school_signal("volume.vwap_position", values).finding == expected


@pytest.mark.parametrize(("values", "expected"), [
    ({"volume": "120", "volume_sma": "100"}, "ABOVE_AVERAGE_PARTICIPATION"),
    ({"volume": "80", "volume_sma": "100"}, "BELOW_AVERAGE_PARTICIPATION"),
    ({"volume": "100", "volume_sma": "100"}, "AT_AVERAGE_PARTICIPATION"),
])
def test_volume_participation_against_average(values, expected):
    assert evaluate_school_signal("volume.participation_vs_average", values).finding == expected


def test_new_school_rules_reject_invalid_domains():
    with pytest.raises(SchoolSignalError, match="mfi_value_out_of_range"):
        evaluate_school_signal("volume.mfi_regime", {"mfi": "101"})
    with pytest.raises(SchoolSignalError, match="cmf_value_out_of_range"):
        evaluate_school_signal("volume.cmf_flow", {"cmf": "1.1"})
    with pytest.raises(SchoolSignalError, match="volume_domain_invalid"):
        evaluate_school_signal("volume.participation_vs_average", {"volume": "10", "volume_sma": "0"})
