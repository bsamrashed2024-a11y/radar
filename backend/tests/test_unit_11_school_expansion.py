from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from radar.analytics.indicators import calculate_indicator
from radar.analytics.school_signals import (
    SCHOOL_RULES, SchoolSignalError, evaluate_indicator_school, evaluate_school_signal,
)
from radar.analytics.timeframes import Candle

BASE = datetime(2026, 1, 1, tzinfo=timezone.utc)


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


def test_rule_registry_has_eleven_distinct_versioned_schools():
    ids = [rule.school_id for rule in SCHOOL_RULES]
    assert len(ids) == 11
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
