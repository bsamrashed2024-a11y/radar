from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from radar.analytics.indicators import calculate_indicator
from radar.analytics.school_signals import (
    SCHOOL_RULES, SchoolSignalError, evaluate_indicator_school as _evaluate_indicator_school,
    evaluate_school_signal as _evaluate_school_signal,
)
from radar.analytics.timeframes import Candle

BASE = datetime(2026, 1, 1, tzinfo=timezone.utc)


def evaluate_school_signal(*args, **kwargs):
    kwargs.setdefault("input_status", "READY")
    return _evaluate_school_signal(*args, **kwargs)


def evaluate_indicator_school(*args, **kwargs):
    kwargs.setdefault("input_status", "READY")
    return _evaluate_indicator_school(*args, **kwargs)


def candles(count=90):
    rows = []
    for i in range(count):
        start = BASE + timedelta(minutes=5 * i)
        close = Decimal("100") + Decimal(i) / Decimal("5") + Decimal(i % 4) * Decimal("0.7")
        op = close - Decimal("0.3")
        rows.append(Candle(
            candle_id=f"c{i}", market_id="BTC-USDT", source_id="fixture-source",
            market_type="SPOT", contract_id=None, quote_currency="USDT", timeframe="5m",
            start=start, end=start + timedelta(minutes=5), open=op,
            high=max(op, close) + Decimal("1.1"), low=min(op, close) - Decimal("0.9"),
            close=close, volume=Decimal(i + 1), volume_unit="BTC",
            volume_semantics="BASE_ASSET", state="CLOSED", kind="NATIVE",
            origin="TEST_FIXTURE", data_state="TEST_FIXTURE", capability_status="UNTESTED",
            source_ts=start + timedelta(minutes=4), received_at=start + timedelta(minutes=4),
            evaluated_at=start + timedelta(minutes=5),
        ))
    return rows


def test_rule_registry_has_at_least_fifty_distinct_versioned_schools():
    ids = [rule.school_id for rule in SCHOOL_RULES]
    assert len(ids) >= 50
    assert len(ids) == len(set(ids))
    assert all(rule.version == "1" for rule in SCHOOL_RULES)


@pytest.mark.parametrize(("values", "expected"), [
    ({"adx": "30", "plus_di": "40", "minus_di": "20"}, "STRONG_UPWARD_TREND"),
    ({"adx": "30", "plus_di": "20", "minus_di": "40"}, "STRONG_DOWNWARD_TREND"),
    ({"adx": "30", "plus_di": "30", "minus_di": "30"}, "STRONG_TREND_DIRECTION_UNRESOLVED"),
    ({"adx": "20", "plus_di": "40", "minus_di": "20"}, "WEAK_OR_NON_TRENDING"),
])
def test_adx_trend_strength_rule(values, expected):
    assert evaluate_school_signal("trend.adx_strength", values).finding == expected


@pytest.mark.parametrize(("values", "expected"), [
    ({"percent_k": "90", "percent_d": "70"}, "OVERBOUGHT_ZONE"),
    ({"percent_k": "10", "percent_d": "20"}, "OVERSOLD_ZONE"),
    ({"percent_k": "50", "percent_d": "40"}, "POSITIVE_MOMENTUM"),
    ({"percent_k": "40", "percent_d": "50"}, "NEGATIVE_MOMENTUM"),
])
def test_stochastic_momentum_rule(values, expected):
    assert evaluate_school_signal("momentum.stochastic_regime", values).finding == expected


@pytest.mark.parametrize(("value", "expected"), [
    ("120", "POSITIVE_EXTREME"), ("-120", "NEGATIVE_EXTREME"),
    ("40", "POSITIVE_MOMENTUM"), ("-40", "NEGATIVE_MOMENTUM"), ("0", "NEUTRAL_MOMENTUM"),
])
def test_cci_momentum_rule(value, expected):
    assert evaluate_school_signal("momentum.cci_regime", {"cci": value}).finding == expected


@pytest.mark.parametrize(("value", "expected"), [
    ("2", "POSITIVE_RATE_OF_CHANGE"), ("-2", "NEGATIVE_RATE_OF_CHANGE"),
    ("0", "FLAT_RATE_OF_CHANGE"),
])
def test_roc_direction_rule(value, expected):
    assert evaluate_school_signal("momentum.roc_direction", {"roc": value}).finding == expected


@pytest.mark.parametrize(("value", "expected"), [
    ("-10", "OVERBOUGHT_ZONE"), ("-90", "OVERSOLD_ZONE"), ("-50", "MID_RANGE"),
])
def test_williams_r_regime_rule(value, expected):
    assert evaluate_school_signal("momentum.williams_r_regime", {"williams_r": value}).finding == expected


@pytest.mark.parametrize(("close", "expected"), [
    ("13", "ABOVE_UPPER_CHANNEL"), ("7", "BELOW_LOWER_CHANNEL"),
    ("11", "UPPER_HALF"), ("9", "LOWER_HALF"), ("10", "AT_MIDLINE"),
])
def test_keltner_channel_position(close, expected):
    values = {"close": close, "upper": "12", "middle": "10", "lower": "8"}
    assert evaluate_school_signal("volatility.keltner_position", values).finding == expected


@pytest.mark.parametrize(("school_id", "indicator_id"), [
    ("trend.adx_strength", "adx"),
    ("momentum.stochastic_regime", "stochastic"),
    ("momentum.cci_regime", "cci"),
    ("momentum.roc_direction", "roc"),
    ("momentum.williams_r_regime", "williams_r"),
    ("volatility.keltner_position", "keltner"),
])
def test_expanded_schools_consume_real_unit10_outputs(school_id, indicator_id):
    source = candles()
    point = calculate_indicator(indicator_id, source)[-1]
    result = evaluate_indicator_school(school_id, [point], source[-1])
    assert result.status == "READY"
    assert result.observed_values


def test_expanded_school_domains_and_channel_order_fail_closed():
    with pytest.raises(SchoolSignalError, match="adx_value_out_of_range"):
        evaluate_school_signal("trend.adx_strength",
                               {"adx": "101", "plus_di": "10", "minus_di": "20"})
    with pytest.raises(SchoolSignalError, match="stochastic_value_out_of_range"):
        evaluate_school_signal("momentum.stochastic_regime",
                               {"percent_k": "101", "percent_d": "20"})
    with pytest.raises(SchoolSignalError, match="williams_r_out_of_range"):
        evaluate_school_signal("momentum.williams_r_regime", {"williams_r": "1"})
    with pytest.raises(SchoolSignalError, match="keltner_channel_order_invalid"):
        evaluate_school_signal("volatility.keltner_position",
                               {"close": "10", "upper": "8", "middle": "10", "lower": "12"})


@pytest.mark.parametrize(("school_id", "values"), [
    ("trend.sma_alignment", {"sma_fast": "12", "sma_slow": "10", "close": "13"}),
    ("trend.wma_alignment", {"wma_fast": "12", "wma_slow": "10", "close": "13"}),
    ("trend.dema_alignment", {"dema_fast": "12", "dema_slow": "10", "close": "13"}),
    ("trend.tema_alignment", {"tema_fast": "12", "tema_slow": "10", "close": "13"}),
    ("trend.supertrend_state", {"close": "12", "supertrend": "10"}),
    ("trend.parabolic_sar_state", {"close": "12", "sar": "10"}),
    ("trend.aroon_state", {"aroon_up": "80", "aroon_down": "20"}),
    ("trend.vortex_state", {"vortex_plus": "1.2", "vortex_minus": "0.8"}),
    ("trend.linear_regression_slope", {"slope": "0.5"}),
    ("trend.donchian_position", {"close": "13", "upper": "12", "lower": "8"}),
    ("structure.pivot_position", {"close": "11", "pivot": "10", "s1": "9", "r1": "12"}),
    ("structure.fibonacci_position", {"close": "10", "fib_382": "11", "fib_618": "9"}),
    ("structure.swing_sequence", {"higher_highs": "1", "higher_lows": "1"}),
    ("momentum.trix_direction", {"trix": "0.2"}),
    ("momentum.ppo_state", {"ppo": "1", "signal": "0.5"}),
    ("momentum.dpo_regime", {"dpo": "-0.2"}),
    ("momentum.fisher_state", {"fisher": "1", "trigger": "0.5"}),
    ("momentum.ultimate_oscillator", {"uo": "75"}),
    ("momentum.awesome_oscillator", {"ao": "-0.4"}),
    ("momentum.kst_state", {"kst": "2", "signal": "1"}),
    ("momentum.force_index", {"force": "100"}),
    ("volatility.stddev_regime", {"stddev": "3", "close": "100", "relative_threshold": "0.02"}),
    ("volatility.bollinger_width", {"bandwidth": "0.1"}),
    ("volatility.atr_expansion", {"atr": "3", "atr_sma": "2"}),
    ("volatility.historical_volatility", {"hv": "0.3"}),
    ("volatility.range_expansion", {"true_range": "3", "tr_sma": "2"}),
    ("volume.obv_direction", {"obv_slope": "10"}),
    ("volume.accumulation_distribution", {"ad_slope": "-10"}),
    ("volume.volume_oscillator", {"volume_osc": "5", "signal": "2"}),
    ("volume.relative_volume", {"volume": "120", "volume_sma": "100"}),
    ("volume.ease_of_movement", {"emv": "0.5"}),
    ("breadth.relative_strength", {"asset_return": "4", "benchmark_return": "2"}),
    ("breadth.advance_decline", {"advancers": "300", "decliners": "100"}),
])
def test_additional_school_methods_have_deterministic_categorical_outputs(school_id, values):
    result = evaluate_school_signal(school_id, values)
    assert result.status == "READY"
    assert result.school_id == school_id
    assert result.version == "1"
    assert result.finding
    assert result.reasons
    assert set(dict(result.observed_values)) == set(values)


def test_additional_school_methods_fail_closed_for_missing_or_non_finite_values():
    with pytest.raises(SchoolSignalError, match="required_value_missing"):
        evaluate_school_signal("trend.sma_alignment", {"sma_fast": "10", "sma_slow": "9"})
    with pytest.raises(SchoolSignalError, match="value_non_finite"):
        evaluate_school_signal("momentum.trix_direction", {"trix": "NaN"})
    with pytest.raises(SchoolSignalError, match="swing_flags_must_be_binary"):
        evaluate_school_signal("structure.swing_sequence", {"higher_highs": "2", "higher_lows": "1"})


def test_unwired_additional_school_does_not_fall_through_to_volume_adapter():
    source = candles()
    point = calculate_indicator("rsi", source)[-1]
    with pytest.raises(SchoolSignalError, match="unit10_adapter_required_for_school"):
        evaluate_indicator_school("trend.supertrend_state", [point], source[-1])


def test_fibonacci_zone_is_orientation_agnostic():
    rising_levels = evaluate_school_signal(
        "structure.fibonacci_position",
        {"close": "10", "fib_382": "11", "fib_618": "9"},
    )
    reversed_levels = evaluate_school_signal(
        "structure.fibonacci_position",
        {"close": "10", "fib_382": "9", "fib_618": "11"},
    )
    assert rising_levels.finding == "WITHIN_RETRACEMENT_ZONE"
    assert reversed_levels.finding == "WITHIN_RETRACEMENT_ZONE"


def test_swing_sequence_does_not_claim_lower_structure_without_lower_swing_inputs():
    result = evaluate_school_signal(
        "structure.swing_sequence", {"higher_highs": "0", "higher_lows": "0"}
    )
    assert result.finding == "NO_HIGHER_HIGH_OR_HIGHER_LOW"


def test_new_sma_alignment_school_uses_unit10_sma_outputs():
    source = candles()
    fast = calculate_indicator("sma", source, {"period": 9})[-1]
    slow = calculate_indicator("sma", source, {"period": 21})[-1]
    result = evaluate_indicator_school("trend.sma_alignment", [fast, slow], source[-1])
    assert result.status == "READY"
    assert set(dict(result.observed_values)) == {"sma_fast", "sma_slow", "close"}


def test_new_bollinger_width_school_uses_unit10_band_outputs():
    source = candles()
    point = calculate_indicator("bollinger", source)[-1]
    result = evaluate_indicator_school("volatility.bollinger_width", [point], source[-1])
    assert result.status == "READY"
    assert dict(result.observed_values)["bandwidth"]


def test_new_relative_volume_school_uses_unit10_volume_sma_output():
    source = candles()
    point = calculate_indicator("volume_sma", source)[-1]
    result = evaluate_indicator_school("volume.relative_volume", [point], source[-1])
    assert result.status == "READY"
    assert set(dict(result.observed_values)) == {"volume", "volume_sma"}


def test_relative_volatility_requires_positive_explicit_threshold():
    with pytest.raises(SchoolSignalError, match="required_value_missing"):
        evaluate_school_signal("volatility.stddev_regime", {"stddev": "3", "close": "100"})
    with pytest.raises(SchoolSignalError, match="relative_volatility_domain_invalid"):
        evaluate_school_signal(
            "volatility.stddev_regime",
            {"stddev": "3", "close": "100", "relative_threshold": "0"},
        )


def test_indicator_school_bridge_defaults_to_unverified_without_gate_result():
    source = candles()
    point = calculate_indicator("rsi", source)[-1]
    result = _evaluate_indicator_school("momentum.rsi_regime", [point], source[-1])
    assert result.status == "BLOCKED"
    assert result.finding == "UNAVAILABLE"
