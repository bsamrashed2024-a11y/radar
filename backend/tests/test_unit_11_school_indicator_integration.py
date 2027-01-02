from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from radar.analytics.indicators import calculate_indicator
from radar.analytics.school_signals import SchoolSignalError, evaluate_indicator_school as _evaluate_indicator_school
from radar.analytics.timeframes import Candle

BASE = datetime(2026, 1, 1, tzinfo=timezone.utc)


def evaluate_indicator_school(*args, **kwargs):
    kwargs.setdefault("input_status", "READY")
    return _evaluate_indicator_school(*args, **kwargs)


def candle_series(count=80):
    rows = []
    for i in range(count):
        start = BASE + timedelta(minutes=5 * i)
        close = Decimal("100") + Decimal(i) / Decimal("5") + Decimal(i % 4) * Decimal("0.7")
        open_price = close - Decimal("0.3")
        rows.append(Candle(
            candle_id=f"c{i}", market_id="BTC-USDT", source_id="fixture-source",
            market_type="SPOT", contract_id=None, quote_currency="USDT",
            timeframe="5m", start=start, end=start + timedelta(minutes=5),
            open=open_price, high=max(open_price, close) + Decimal("1.1"),
            low=min(open_price, close) - Decimal("0.9"), close=close,
            volume=Decimal(i + 1), volume_unit="BTC", volume_semantics="BASE_ASSET",
            state="CLOSED", kind="NATIVE", origin="TEST_FIXTURE",
            data_state="TEST_FIXTURE", capability_status="UNTESTED",
            source_ts=start + timedelta(minutes=4), received_at=start + timedelta(minutes=4),
            evaluated_at=start + timedelta(minutes=5),
        ))
    return rows


def test_ema_school_consumes_real_unit10_ema9_and_ema21_points():
    candles = candle_series()
    points = [
        calculate_indicator("ema", candles, {"period": 9})[-1],
        calculate_indicator("ema", candles, {"period": 21})[-1],
    ]
    result = evaluate_indicator_school("trend.ema_alignment", points, candles[-1])
    assert result.status == "READY"
    assert result.observed_values


@pytest.mark.parametrize(("school_id", "indicator_id"), [
    ("momentum.rsi_regime", "rsi"),
    ("momentum.macd_state", "macd"),
    ("volatility.bollinger_position", "bollinger"),
    ("volatility.atr_regime", "atr"),
])
def test_indicator_school_consumes_actual_unit10_indicator_points(school_id, indicator_id):
    candles = candle_series()
    point = calculate_indicator(indicator_id, candles)[-1]
    result = evaluate_indicator_school(school_id, [point], candles[-1])
    assert result.status == "READY"
    assert result.observed_values


def test_indicator_school_rejects_mismatched_candle_identity():
    candles = candle_series()
    point = calculate_indicator("rsi", candles)[-1]
    other = replace(candles[-1], candle_id="other-candle")
    with pytest.raises(SchoolSignalError, match="indicator_candle_identity_mismatch"):
        evaluate_indicator_school("momentum.rsi_regime", [point], other)


def test_indicator_school_blocks_non_ready_indicator_points():
    candles = candle_series()
    point = calculate_indicator("rsi", candles)[-1]
    point = replace(point, status="INSUFFICIENT_HISTORY", values={})
    result = evaluate_indicator_school("momentum.rsi_regime", [point], candles[-1])
    assert result.status == "BLOCKED"


def test_indicator_school_rejects_ambiguous_ema_period_selection():
    candles = candle_series()
    point = calculate_indicator("ema", candles, {"period": 9})[-1]
    with pytest.raises(SchoolSignalError, match="indicator_point_selection_invalid"):
        evaluate_indicator_school("trend.ema_alignment", [point], candles[-1])


def test_indicator_school_rejects_open_candle():
    candles = candle_series()
    point = calculate_indicator("rsi", candles)[-1]
    open_candle = replace(candles[-1], state="OPEN")
    result = evaluate_indicator_school("momentum.rsi_regime", [point], open_candle)
    assert result.status == "BLOCKED"


@pytest.mark.parametrize(("school_id", "indicator_id"), [
    ("trend.ichimoku_cloud_position", "ichimoku"),
    ("trend.ichimoku_conversion_base", "ichimoku"),
    ("momentum.stoch_rsi_regime", "stoch_rsi"),
    ("volume.mfi_regime", "mfi"),
    ("volume.cmf_flow", "cmf"),
    ("volume.vwap_position", "vwap"),
    ("volume.participation_vs_average", "volume_sma"),
])
def test_additional_school_families_bind_to_unit10_points(school_id, indicator_id):
    candles = candle_series(90)
    point = calculate_indicator(indicator_id, candles)[-1]
    result = evaluate_indicator_school(school_id, [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == school_id
    assert result.observed_values


def test_vwap_school_fails_closed_when_session_is_partial():
    candles = candle_series(90)
    partial = candles[1:]
    point = calculate_indicator("vwap", partial)[-1]
    result = evaluate_indicator_school("volume.vwap_position", [point], partial[-1])
    assert result.status == "BLOCKED"


def test_wma_school_consumes_real_unit10_wma9_and_wma21_points():
    candles = candle_series()
    points = [
        calculate_indicator("wma", candles, {"period": 9})[-1],
        calculate_indicator("wma", candles, {"period": 21})[-1],
    ]
    result = evaluate_indicator_school("trend.wma_alignment", points, candles[-1])
    assert result.status == "READY"
    assert result.school_id == "trend.wma_alignment"
    assert result.observed_values


def test_donchian_school_uses_prior_channel_and_current_closed_candle():
    candles = candle_series(90)
    point = calculate_indicator("donchian", candles, {"period": 20})[-1]
    result = evaluate_indicator_school("trend.donchian_position", [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == "trend.donchian_position"
    assert result.observed_values

@pytest.mark.parametrize(("school_id", "indicator_id"), [
    ("trend.dema_alignment", "dema"),
    ("trend.tema_alignment", "tema"),
])
def test_dema_tema_schools_consume_real_unit10_fast_and_slow_outputs(school_id, indicator_id):
    candles = candle_series(90)
    points = [
        calculate_indicator(indicator_id, candles, {"period": 9})[-1],
        calculate_indicator(indicator_id, candles, {"period": 21})[-1],
    ]
    result = evaluate_indicator_school(school_id, points, candles[-1])
    assert result.status == "READY"
    assert result.school_id == school_id
    assert result.observed_values



def test_indicator_school_bridge_is_unverified_by_default():
    candles = candle_series()
    point = calculate_indicator("rsi", candles)[-1]
    result = _evaluate_indicator_school("momentum.rsi_regime", [point], candles[-1])
    assert result.status == "BLOCKED"
    assert result.finding == "UNAVAILABLE"


def test_aroon_school_consumes_real_unit10_aroon_output():
    candles = candle_series(80)
    point = calculate_indicator("aroon", candles, {"period": 25})[-1]
    result = evaluate_indicator_school("trend.aroon_state", [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == "trend.aroon_state"
    assert result.finding in {"POSITIVE_RELATION", "NEGATIVE_RELATION", "BALANCED_RELATION"}
    assert dict(result.observed_values).keys() == {"aroon_up", "aroon_down"}


def test_vortex_school_consumes_real_unit10_vortex_output():
    candles = candle_series(80)
    point = calculate_indicator("vortex", candles, {"period": 14})[-1]
    result = evaluate_indicator_school("trend.vortex_state", [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == "trend.vortex_state"
    assert result.finding in {"POSITIVE_RELATION", "NEGATIVE_RELATION", "BALANCED_RELATION"}
    assert dict(result.observed_values).keys() == {"vortex_plus", "vortex_minus"}



@pytest.mark.parametrize(("school_id", "indicator_id"), [
    ("trend.sma_alignment", "sma"),
    ("trend.adx_strength", "adx"),
    ("momentum.stochastic_regime", "stochastic"),
    ("volatility.keltner_position", "keltner"),
    ("volatility.bollinger_width", "bollinger"),
    ("volume.relative_volume", "volume_sma"),
])
def test_existing_unit10_adapters_cover_additional_canonical_school_rules(school_id, indicator_id):
    candles = candle_series(100)
    if school_id == "trend.sma_alignment":
        points = [
            calculate_indicator("sma", candles, {"period": 9})[-1],
            calculate_indicator("sma", candles, {"period": 21})[-1],
        ]
    else:
        points = [calculate_indicator(indicator_id, candles)[-1]]
    result = evaluate_indicator_school(school_id, points, candles[-1])
    assert result.status == "READY"
    assert result.school_id == school_id
    assert result.observed_values


def test_unit10_school_adapter_rejects_mixed_indicator_candle_outputs():
    candles = candle_series(100)
    rsi = calculate_indicator("rsi", candles)[-1]
    macd = calculate_indicator("macd", candles)[-1]
    with pytest.raises(SchoolSignalError, match="indicator_candle_identity_mismatch"):
        evaluate_indicator_school("momentum.rsi_regime", [rsi, replace(macd, candle_id="other")], candles[-1])

@pytest.mark.parametrize(("school_id", "indicator_id"), [
    ("momentum.cci_regime", "cci"),
    ("momentum.roc_direction", "roc"),
    ("momentum.williams_r_regime", "williams_r"),
])
def test_unit10_momentum_adapters_cover_cci_roc_and_williams_r(school_id, indicator_id):
    candles = candle_series(100)
    point = calculate_indicator(indicator_id, candles)[-1]
    result = evaluate_indicator_school(school_id, [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == school_id
    assert result.observed_values
    assert result.finding != "UNAVAILABLE"


def test_unit10_school_adapter_rejects_same_candle_from_different_source():
    candles = candle_series(100)
    point = calculate_indicator("cci", candles)[-1]
    other = replace(candles[-1], source_id="different-source")
    with pytest.raises(SchoolSignalError, match="indicator_candle_identity_mismatch"):
        evaluate_indicator_school("momentum.cci_regime", [point], other)


def test_unit10_school_adapter_rejects_same_identity_with_different_interval_end():
    candles = candle_series(100)
    point = calculate_indicator("roc", candles)[-1]
    other = replace(candles[-1], end=candles[-1].end + timedelta(minutes=5))
    with pytest.raises(SchoolSignalError, match="indicator_candle_identity_mismatch"):
        evaluate_indicator_school("momentum.roc_direction", [point], other)


def test_unit10_linear_regression_slope_binds_to_canonical_trend_school():
    candles = candle_series(100)
    point = calculate_indicator("linear_regression", candles, {"period": 14})[-1]
    result = evaluate_indicator_school(
        "trend.linear_regression_slope", [point], candles[-1]
    )
    assert result.status == "READY"
    assert result.school_id == "trend.linear_regression_slope"
    assert Decimal(dict(result.observed_values)["slope"]) == point.values["slope"]


def test_unit10_obv_slope_binds_to_canonical_volume_school():
    candles = candle_series(100)
    point = calculate_indicator("obv_slope", candles, {"period": 14})[-1]
    result = evaluate_indicator_school("volume.obv_direction", [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == "volume.obv_direction"
    assert Decimal(dict(result.observed_values)["obv_slope"]) == point.values["obv_slope"]


def test_unit10_range_expansion_binds_to_canonical_volatility_school():
    candles = candle_series(100)
    point = calculate_indicator("range_expansion", candles, {"period": 14})[-1]
    result = evaluate_indicator_school("volatility.range_expansion", [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == "volatility.range_expansion"
    assert Decimal(dict(result.observed_values)["tr_sma"]) == point.values["tr_sma"]


def test_unit10_atr_expansion_binds_to_canonical_volatility_school():
    candles = candle_series(100)
    point = calculate_indicator("atr_expansion", candles, {"period": 14})[-1]
    result = evaluate_indicator_school("volatility.atr_expansion", [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == "volatility.atr_expansion"
    assert Decimal(dict(result.observed_values)["atr_sma"]) == point.values["atr_sma"]


def test_unit10_volume_oscillator_binds_to_canonical_volume_school():
    candles = candle_series(100)
    point = calculate_indicator(
        "volume_oscillator", candles, {"fast": 5, "slow": 20, "signal": 5}
    )[-1]
    result = evaluate_indicator_school("volume.volume_oscillator", [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == "volume.volume_oscillator"
    assert Decimal(dict(result.observed_values)["volume_osc"]) == point.values["volume_osc"]


def test_unit10_accumulation_distribution_slope_binds_to_canonical_volume_school():
    candles = candle_series(100)
    point = calculate_indicator("ad_slope", candles, {"period": 14})[-1]
    result = evaluate_indicator_school(
        "volume.accumulation_distribution", [point], candles[-1]
    )
    assert result.status == "READY"
    assert result.school_id == "volume.accumulation_distribution"
    assert Decimal(dict(result.observed_values)["ad_slope"]) == point.values["ad_slope"]


def test_unit10_ppo_binds_to_canonical_ppo_school_rule():
    candles = candle_series(100)
    point = calculate_indicator(
        "ppo", candles, {"fast": 5, "slow": 12, "signal": 4}
    )[-1]
    result = evaluate_indicator_school("momentum.ppo_state", [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == "momentum.ppo_state"
    assert result.finding in {"POSITIVE_RELATION", "NEGATIVE_RELATION", "BALANCED_RELATION"}
    assert Decimal(dict(result.observed_values)["ppo"]) == point.values["ppo"]
    assert Decimal(dict(result.observed_values)["signal"]) == point.values["signal"]



def test_trix_school_consumes_real_unit10_trix_output():
    candles = candle_series(100)
    point = calculate_indicator("trix", candles, {"period": 15})[-1]
    result = evaluate_indicator_school("momentum.trix_direction", [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == "momentum.trix_direction"
    assert dict(result.observed_values).keys() == {"trix"}



def test_dpo_school_consumes_real_unit10_dpo_output():
    candles = candle_series(100)
    point = calculate_indicator("dpo", candles, {"period": 20})[-1]
    result = evaluate_indicator_school("momentum.dpo_regime", [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == "momentum.dpo_regime"
    assert Decimal(dict(result.observed_values)["dpo"]) == point.values["value"]



def test_awesome_oscillator_school_consumes_real_unit10_output():
    candles = candle_series(100)
    point = calculate_indicator("awesome_oscillator", candles)[-1]
    result = evaluate_indicator_school(
        "momentum.awesome_oscillator", [point], candles[-1]
    )
    assert result.status == "READY"
    assert result.school_id == "momentum.awesome_oscillator"
    assert Decimal(dict(result.observed_values)["ao"]) == point.values["value"]



def test_unit10_fisher_transform_binds_to_canonical_fisher_school():
    candles = candle_series(100)
    point = calculate_indicator("fisher", candles, {"period": 10})[-1]
    result = evaluate_indicator_school("momentum.fisher_state", [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == "momentum.fisher_state"
    assert Decimal(dict(result.observed_values)["fisher"]) == point.values["fisher"]
    assert Decimal(dict(result.observed_values)["trigger"]) == point.values["trigger"]



def test_unit10_ultimate_oscillator_binds_to_canonical_momentum_school():
    candles = candle_series(100)
    point = calculate_indicator("ultimate_oscillator", candles)[-1]
    result = evaluate_indicator_school(
        "momentum.ultimate_oscillator", [point], candles[-1]
    )
    assert result.status == "READY"
    assert result.school_id == "momentum.ultimate_oscillator"
    assert Decimal(dict(result.observed_values)["uo"]) == point.values["uo"]



def test_unit10_force_index_binds_to_canonical_momentum_school():
    candles = candle_series(100)
    point = calculate_indicator("force_index", candles)[-1]
    result = evaluate_indicator_school("momentum.force_index", [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == "momentum.force_index"
    assert Decimal(dict(result.observed_values)["force"]) == point.values["force"]



def test_unit10_kst_binds_to_canonical_kst_school_rule():
    candles = candle_series(120)
    point = calculate_indicator("kst", candles)[-1]
    result = evaluate_indicator_school("momentum.kst_state", [point], candles[-1])
    assert result.status == "READY"
    assert result.school_id == "momentum.kst_state"
    assert Decimal(dict(result.observed_values)["kst"]) == point.values["kst"]
    assert Decimal(dict(result.observed_values)["signal"]) == point.values["signal"]
