from datetime import datetime, timedelta, timezone
from dataclasses import replace
from decimal import Decimal
from decimal import ROUND_HALF_EVEN, localcontext

import pytest

from radar.analytics.indicators import (
    IndicatorInputError, calculate_indicator, canonical_decimal,
)
from radar.analytics.timeframes import Candle

UTC = timezone.utc
BASE = datetime(2026, 1, 1, 0, 0, tzinfo=UTC)


def candles(count=70):
    result = []
    for i in range(count):
        start = BASE + timedelta(minutes=5 * i)
        close = Decimal("100") + Decimal(i) / Decimal("5") + Decimal(i % 4) * Decimal("0.7")
        open_price = close - Decimal("0.3")
        high = max(open_price, close) + Decimal("1.1")
        low = min(open_price, close) - Decimal("0.9")
        result.append(Candle(
            candle_id=f"c{i}", market_id="BTC-USDT", source_id="fixture-source",
            market_type="SPOT", contract_id=None, quote_currency="USDT",
            timeframe="5m", start=start, end=start + timedelta(minutes=5),
            open=open_price, high=high, low=low, close=close,
            volume=Decimal(i + 1), volume_unit="BTC", volume_semantics="BASE_ASSET",
            state="CLOSED", kind="NATIVE", origin="TEST_FIXTURE",
            data_state="TEST_FIXTURE", capability_status="UNTESTED",
            source_ts=start + timedelta(minutes=4),
            received_at=start + timedelta(minutes=4),
            evaluated_at=start + timedelta(minutes=5),
        ))
    return result


@pytest.mark.parametrize("indicator,first_ready", [
    ("sma", 19), ("ema", 19), ("macd", 33), ("adx", 27), ("trix", 43), ("dpo", 30), ("awesome_oscillator", 33), ("fisher", 10), ("ultimate_oscillator", 27), ("force_index", 13),
    ("dema", 38), ("tema", 57),
    ("ichimoku", 51), ("rsi", 14), ("stochastic", 17),
    ("stoch_rsi", 31), ("cci", 19), ("williams_r", 13),
    ("roc", 12), ("bollinger", 19), ("atr", 13),
    ("keltner", 19), ("obv", 0), ("vwap", 0),
    ("mfi", 14), ("cmf", 19), ("volume_sma", 19), ("aroon", 24), ("vortex", 14), ("obv_slope", 14), ("range_expansion", 13), ("atr_expansion", 26), ("volume_oscillator", 23), ("ad_slope", 14),
])
def test_all_registered_indicators_emit_after_warmup(indicator, first_ready):
    points = calculate_indicator(indicator, candles())
    assert len(points) == 70
    assert points[first_ready].status == "READY"
    assert points[first_ready].values
    assert all(point.formula_version == "1" for point in points)
    assert all(point.formula_id == f"radar.indicator.{indicator}" for point in points)


def test_sma_golden_vector_and_decimal_serialization():
    source = candles(25)
    points = calculate_indicator("sma", source, {"period": 5})
    expected = sum((source[i].close for i in range(5)), Decimal(0)) / Decimal(5)
    assert points[4].values["value"] == expected
    assert canonical_decimal(Decimal("12.340000")) == "12.34"


def test_roc_uses_exact_prior_close():
    source = candles(20)
    point = calculate_indicator("roc", source, {"period": 5})[5]
    expected = Decimal(100) * (source[5].close / source[0].close - Decimal(1))
    assert point.values["value"] == expected


def test_open_candles_are_excluded_from_default_calculation():
    source = candles(25)
    source[10] = replace(source[10], state="OPEN")
    points = calculate_indicator("sma", source, {"period": 5})
    assert len(points) == 24
    assert all(point.candle_id != "c10" for point in points)


def test_gap_splits_rolling_window_and_is_not_bridged():
    source = candles(50)
    gapped = source[:25] + source[26:]
    points = calculate_indicator("sma", gapped, {"period": 20})
    assert points[25 + 19].status == "READY"
    assert points[25 + 18].status == "INSUFFICIENT_HISTORY"


def test_mixed_market_identity_is_rejected():
    source = candles(4)
    source[3] = replace(source[3], market_id="ETH-USDT")
    with pytest.raises(IndicatorInputError, match="mixed_market"):
        calculate_indicator("sma", source)


def test_duplicate_or_out_of_order_candles_are_rejected():
    source = candles(4)
    with pytest.raises(IndicatorInputError, match="duplicate_or_out_of_order"):
        calculate_indicator("sma", [source[0], source[2], source[1]])


def test_invalid_parameters_fail_closed():
    with pytest.raises(IndicatorInputError, match="out_of_bounds"):
        calculate_indicator("rsi", candles(), {"period": 1})
    with pytest.raises(IndicatorInputError, match="macd_fast"):
        calculate_indicator("macd", candles(), {"fast": 30, "slow": 20})


def test_flat_rsi_reports_no_variation_not_a_fabricated_value():
    source = candles(20)
    flat = []
    for i, candle in enumerate(source):
        flat.append(Candle(
            candle_id=f"flat{i}", market_id=candle.market_id, source_id=candle.source_id,
            market_type=candle.market_type, contract_id=candle.contract_id,
            quote_currency=candle.quote_currency, timeframe=candle.timeframe,
            start=candle.start, end=candle.end,
            open=Decimal("100"), high=Decimal("100"), low=Decimal("100"), close=Decimal("100"),
            volume=candle.volume, volume_unit=candle.volume_unit,
            volume_semantics=candle.volume_semantics, state="CLOSED", kind="NATIVE",
            origin="TEST_FIXTURE", data_state="TEST_FIXTURE",
            capability_status="UNTESTED", source_ts=candle.source_ts,
            received_at=candle.received_at, evaluated_at=candle.evaluated_at,
        ))
    points = calculate_indicator("rsi", flat)
    assert points[14].status == "NO_VARIATION"
    assert points[14].values == {}


def test_future_appended_candle_does_not_change_prior_outputs():
    source = candles(40)
    before = calculate_indicator("sma", source, {"period": 10})
    after = calculate_indicator("sma", candles(41), {"period": 10})
    assert [p.values for p in before] == [p.values for p in after[:40]]


@pytest.mark.parametrize("indicator,period", [
    ("mfi", 14), ("cmf", 20), ("volume_sma", 20),
])
def test_volume_semantics_change_invalidates_only_affected_rolling_windows(indicator, period):
    source = candles(35)
    source[-1] = replace(source[-1], volume_unit="QUOTE_USDT", volume_semantics="QUOTE_ASSET")
    points = calculate_indicator(indicator, source)
    first_ready = period if indicator == "mfi" else period - 1
    assert points[first_ready].status == "READY"
    assert points[-1].status == "UNVERIFIED"


def test_obv_does_not_retroactively_invalidate_valid_prefix():
    source = candles(12)
    source[-1] = replace(source[-1], volume_unit="QUOTE_USDT", volume_semantics="QUOTE_ASSET")
    points = calculate_indicator("obv", source)
    assert points[-2].status == "READY"
    assert points[-1].status == "UNVERIFIED"


def test_vwap_remains_unverified_after_missing_session_volume_until_utc_reset():
    source = candles(8)
    source[3] = replace(
        source[3], volume_unit="QUOTE_USDT", volume_semantics="QUOTE_ASSET"
    )
    points = calculate_indicator("vwap", source)
    assert points[2].status == "READY"
    assert all(point.status == "UNVERIFIED" for point in points[3:])


def test_vwap_fails_closed_when_input_begins_mid_utc_session():
    source = [
        replace(
            candle,
            start=candle.start + timedelta(minutes=5),
            end=candle.end + timedelta(minutes=5),
            source_ts=candle.source_ts + timedelta(minutes=5),
            received_at=candle.received_at + timedelta(minutes=5),
            evaluated_at=candle.evaluated_at + timedelta(minutes=5),
        )
        for candle in candles(8)
    ]
    points = calculate_indicator("vwap", source)
    assert all(point.status == "UNVERIFIED" for point in points)
    assert all(point.values == {} for point in points)


@pytest.mark.parametrize("timeframe", ["1w", "1M"])
def test_vwap_fails_closed_for_timeframes_without_intraday_day_boundaries(timeframe):
    start = (
        datetime(2026, 1, 5, tzinfo=UTC) if timeframe == "1w"
        else datetime(2026, 1, 1, tzinfo=UTC)
    )
    end = (
        datetime(2026, 1, 12, tzinfo=UTC) if timeframe == "1w"
        else datetime(2026, 2, 1, tzinfo=UTC)
    )
    source = [
        replace(
            candle, timeframe=timeframe, start=start, end=end,
            source_ts=start + timedelta(minutes=4),
            received_at=start + timedelta(minutes=4), evaluated_at=end,
        )
        for candle in candles(1)
    ]
    points = calculate_indicator("vwap", source)
    assert points[0].status == "UNVERIFIED"
    assert points[0].values == {}


def test_indicator_point_preserves_market_temporal_and_volume_lineage():
    source = candles(8)
    points = calculate_indicator("sma", source, {"period": 3})
    point = points[4]
    assert point.market_type == "SPOT"
    assert point.contract_id is None
    assert point.quote_currency == "USDT"
    assert point.source_ts == source[4].source_ts
    assert point.received_at == source[4].received_at
    assert point.interval_start == source[2].start
    assert point.interval_end == source[4].end
    assert point.input_count == 3
    assert point.input_candle_ids == ("c2", "c3", "c4")
    assert point.volume_unit == "BTC"
    assert point.volume_semantics == "BASE_ASSET"
    assert point.missing_interval_state == "CONTIGUOUS"
    assert point.output_unit == "PRICE"
    serialized = point.as_dict()
    assert serialized["input_count"] == 3
    assert serialized["output_unit"] == "PRICE"



def test_indicator_point_preserves_each_consumed_input_provenance_record():
    source = candles(8)
    source[3] = replace(
        source[3],
        source_ts=source[3].start + timedelta(minutes=3),
        received_at=source[3].start + timedelta(minutes=4),
        evaluated_at=source[3].end,
    )
    point = calculate_indicator("sma", source, {"period": 3})[5]
    assert point.input_count == 3
    assert point.input_candle_ids == ("c3", "c4", "c5")
    assert len(point.input_provenance) == 3
    record = point.input_provenance[0]
    assert record["candle_id"] == "c3"
    assert record["source_id"] == "fixture-source"
    assert record["market_type"] == "SPOT"
    assert record["source_ts"] == source[3].source_ts
    assert record["received_at"] == source[3].received_at
    assert record["evaluated_at"] == source[3].evaluated_at
    assert record["interval_start"] == source[3].start
    assert record["interval_end"] == source[3].end
    assert record["state"] == "CLOSED"
    assert record["data_state"] == "TEST_FIXTURE"
    assert record["capability_status"] == "UNTESTED"
    assert record["volume_unit"] == "BTC"
    assert record["volume_semantics"] == "BASE_ASSET"
    serialized = point.as_dict()["input_provenance"][0]
    assert serialized["source_ts"] == source[3].source_ts.isoformat()
    assert serialized["evaluated_at"] == source[3].evaluated_at.isoformat()
    assert serialized["parent_ids"] == ()

def test_indicator_point_marks_gap_reset_and_starts_new_lineage_segment():
    source = candles(8)
    gapped = source[:4] + source[5:]
    points = calculate_indicator("sma", gapped, {"period": 2})
    after_gap = next(point for point in points if point.candle_id == "c5")
    assert after_gap.missing_interval_state == "GAP_RESET"
    assert after_gap.interval_start == source[5].start
    assert after_gap.input_count == 1
    assert after_gap.input_candle_ids == ("c5",)


# Static end-of-series golden vectors independently calculated from the documented
# v1 equations (not obtained by calling the production indicator implementation).
# Fixture: 70 deterministic CLOSED 5m candles generated by candles() above.
INDEPENDENT_GOLDEN_VECTORS = {
    "sma": {"value": "112.95"},
    "ema": {"value": "112.8970886196393809804584346"},
    "macd": {
        "macd": "1.354058841944290044524257115",
        "signal": "1.394075072326915098123568794",
        "histogram": "-0.04001623038262505359931167912",
    },
    "adx": {
        "adx": "17.76948701112288503943518941",
        "plus_di": "26.63886012247504650942318424",
        "minus_di": "19.56565636730610994760598023",
    },
    "ichimoku": {
        "tenkan": "114.1", "kijun": "112.1", "span_a": "113.1", "span_b": "109.7",
    },
    "rsi": {"value": "57.65423414476513890709104890"},
    "stochastic": {
        "percent_k": "68.68686868686868686868686869",
        "percent_d": "72.67502612330198537095088819",
    },
    "stoch_rsi": {
        "percent_k": "44.33920527542147874724363044",
        "percent_d": "55.42595728520780203042959611",
    },
    "cci": {"value": "94.80122324159021406727828746"},
    "williams_r": {"value": "-31.81818181818181818181818182"},
    "roc": {"value": "2.140945584299732381801962533"},
    "bollinger": {
        "upper": "115.5824893162176366181219165",
        "middle": "112.95",
        "lower": "110.3175106837823633818780835",
    },
    "atr": {"value": "2.506280966467570681051292307"},
    "keltner": {
        "upper": "117.9096505525745223425610192",
        "middle": "112.8970886196393809804584346",
        "lower": "107.8845266867042396183558500",
    },
    "obv": {"value": "1226"},
    "vwap": {"value": "110.2015962441314553990610329"},
    "mfi": {"value": "71.91346020716653322367105811"},
    "cmf": {"value": "0.04347826086956521739130434783"},
    "volume_sma": {"value": "60.5"},
}


@pytest.mark.parametrize("indicator,expected", INDEPENDENT_GOLDEN_VECTORS.items())
def test_all_19_indicators_match_independent_static_golden_vectors(indicator, expected):
    point = calculate_indicator(indicator, candles(70))[-1]
    assert point.status == "READY"
    assert set(point.values) == set(expected)
    for field, expected_decimal in expected.items():
        assert point.values[field] == Decimal(expected_decimal)


def test_ichimoku_forward_displacement_is_display_only_metadata():
    point = calculate_indicator("ichimoku", candles(70))[-1]
    assert point.status == "READY"
    assert point.display_shift_periods == 26
    assert point.as_dict()["display_shift_periods"] == 26
    assert point.value_display_shift_periods == {
        "tenkan": 0, "kijun": 0, "span_a": 26, "span_b": 26,
    }
    assert point.as_dict()["value_display_shift_periods"] == point.value_display_shift_periods
    assert point.candle_id == "c69"


@pytest.mark.parametrize("indicator,expected_status", [
    ("sma", "READY"),
    ("ema", "READY"),
    ("macd", "READY"),
    ("adx", "NO_VARIATION"),
    ("ichimoku", "READY"),
    ("rsi", "NO_VARIATION"),
    ("stochastic", "NO_VARIATION"),
    ("stoch_rsi", "NO_VARIATION"),
    ("cci", "NO_VARIATION"),
    ("williams_r", "NO_VARIATION"),
    ("roc", "READY"),
    ("bollinger", "NO_VARIATION"),
    ("atr", "NO_VARIATION"),
    ("keltner", "NO_VARIATION"),
    ("obv", "READY"),
    ("vwap", "READY"),
    ("mfi", "NO_VARIATION"),
    ("cmf", "NO_VARIATION"),
    ("volume_sma", "READY"),
])
def test_all_indicators_have_explicit_flat_market_semantics(indicator, expected_status):
    flat = [
        replace(candle, open=Decimal("100"), high=Decimal("100"),
                low=Decimal("100"), close=Decimal("100"))
        for candle in candles(70)
    ]
    point = calculate_indicator(indicator, flat)[-1]
    assert point.status == expected_status
    if expected_status == "NO_VARIATION":
        assert point.values == {}
    else:
        assert all(value.is_finite() for value in point.values.values())


def test_zero_volume_vwap_and_money_flow_are_explicit_not_fabricated():
    zero_volume = [
        replace(candle, volume=Decimal("0"))
        for candle in candles(70)
    ]
    for indicator in ("vwap", "mfi", "cmf"):
        point = calculate_indicator(indicator, zero_volume)[-1]
        assert point.status == "NO_VARIATION"
        assert point.values == {}
    volume_point = calculate_indicator("volume_sma", zero_volume)[-1]
    assert volume_point.status == "READY"
    assert volume_point.values == {"value": Decimal("0")}


def test_iso_timestamp_inputs_are_normalized_before_indicator_calculation():
    source = [
        replace(
            candle,
            start=candle.start.isoformat(),
            end=candle.end.isoformat(),
            source_ts=candle.source_ts.isoformat(),
            received_at=candle.received_at.isoformat(),
            evaluated_at=candle.evaluated_at.isoformat(),
        )
        for candle in candles(25)
    ]
    points = calculate_indicator("vwap", source)
    assert points[-1].status == "READY"
    serialized = points[-1].as_dict()
    assert serialized["evaluated_at"].endswith("+00:00")
    assert serialized["interval_start"].endswith("+00:00")


@pytest.mark.parametrize("indicator,parameters,expected_ids", [
    ("sma", {"period": 3}, ("c3", "c4", "c5")),
    ("stochastic", {"period": 3, "smooth_k": 2, "smooth_d": 2}, ("c1", "c2", "c3", "c4", "c5")),
    ("roc", {"period": 3}, ("c2", "c5")),
    ("mfi", {"period": 3}, ("c2", "c3", "c4", "c5")),
    ("ichimoku", {"conversion": 2, "base": 3, "span_b": 4}, ("c2", "c3", "c4", "c5")),
])
def test_bounded_indicators_record_only_their_actual_dependency_window(
    indicator, parameters, expected_ids
):
    point = calculate_indicator(indicator, candles(10), parameters)[5]
    assert point.input_candle_ids == expected_ids
    assert point.input_count == len(expected_ids)
    assert tuple(item["candle_id"] for item in point.input_provenance) == expected_ids


@pytest.mark.parametrize("indicator,parameters", [
    ("ema", {"period": 3}),
    ("rsi", {"period": 3}),
    ("macd", {"fast": 2, "slow": 3, "signal": 2}),
    ("adx", {"period": 3}),
    ("atr", {"period": 3}),
    ("obv", {}),
])
def test_recursive_indicators_retain_required_segment_history(indicator, parameters):
    point = calculate_indicator(indicator, candles(12), parameters)[8]
    assert point.input_candle_ids == tuple(f"c{i}" for i in range(9))
    assert point.input_count == 9


def test_cmf_zero_range_candle_contributes_zero_without_invalidating_window():
    source = candles(25)
    source[10] = replace(
        source[10],
        open=source[10].close,
        high=source[10].close,
        low=source[10].close,
    )
    point = calculate_indicator("cmf", source)[-1]
    window = source[-20:]
    total_volume = sum((c.volume for c in window), Decimal(0))
    flow_volume = sum((
        (((c.close - c.low) - (c.high - c.close)) / (c.high - c.low)) * c.volume
        for c in window if c.high != c.low
    ), Decimal(0))
    assert point.status == "READY"
    assert abs(point.values["value"] - (flow_volume / total_volume)) < Decimal("1e-27")


def test_vwap_lineage_resets_at_utc_day_boundary():
    source = candles(300)
    point = calculate_indicator("vwap", source)[290]
    assert point.status == "READY"
    assert point.input_candle_ids == ("c288", "c289", "c290")
    assert point.input_count == 3


@pytest.mark.parametrize(
    "indicator,parameters,lookback",
    [
        ("sma", {"period": 3}, 3),
        ("cci", {"period": 3}, 3),
        ("williams_r", {"period": 3}, 3),
        ("bollinger", {"period": 3}, 3),
        ("cmf", {"period": 3}, 3),
        ("volume_sma", {"period": 3}, 3),
        ("stochastic", {"period": 3, "smooth_k": 2, "smooth_d": 2}, 5),
        ("ichimoku", {"conversion": 2, "base": 3, "span_b": 4}, 4),
        ("mfi", {"period": 3}, 4),
    ],
)
@pytest.mark.parametrize("point_index", [5, 8])
def test_bounded_indicator_lineage_is_exact_at_multiple_output_positions(
    indicator, parameters, lookback, point_index
):
    source = candles(12)
    point = calculate_indicator(indicator, source, parameters)[point_index]
    expected_ids = tuple(
        f"c{i}" for i in range(point_index - lookback + 1, point_index + 1)
    )
    assert point.input_candle_ids == expected_ids
    assert point.input_count == lookback
    assert tuple(item["candle_id"] for item in point.input_provenance) == expected_ids
    assert point.interval_start == source[point_index - lookback + 1].start
    assert point.interval_end == source[point_index].end


@pytest.mark.parametrize(
    "indicator,parameters",
    [
        ("ema", {"period": 3}),
        ("macd", {"fast": 2, "slow": 3, "signal": 2}),
        ("adx", {"period": 3}),
        ("rsi", {"period": 3}),
        ("stoch_rsi", {"rsi_period": 3, "period": 3, "smooth_k": 2, "smooth_d": 2}),
        ("atr", {"period": 3}),
        ("keltner", {"ema_period": 3, "atr_period": 3, "multiplier": Decimal("2")}),
        ("obv", {}),
    ],
)
@pytest.mark.parametrize("point_index", [5, 8])
def test_recursive_and_cumulative_lineage_keeps_full_contiguous_history(
    indicator, parameters, point_index
):
    source = candles(12)
    point = calculate_indicator(indicator, source, parameters)[point_index]
    expected_ids = tuple(f"c{i}" for i in range(point_index + 1))
    assert point.input_candle_ids == expected_ids
    assert point.input_count == point_index + 1
    assert tuple(item["candle_id"] for item in point.input_provenance) == expected_ids
    assert point.interval_start == source[0].start
    assert point.interval_end == source[point_index].end


def test_wma_matches_independent_weighted_golden_value():
    source = candles(25)
    period = 5
    window = source[-period:]
    denominator = Decimal(period * (period + 1) // 2)
    expected = sum((c.close * Decimal(weight) for weight, c in enumerate(window, 1)), Decimal(0)) / denominator
    point = calculate_indicator("wma", source, {"period": period})[-1]
    assert point.status == "READY"
    assert point.values == {"value": expected}
    assert point.input_candle_ids == tuple(f"c{i}" for i in range(20, 25))


def test_wma_resets_after_gap_and_does_not_use_open_candles():
    source = candles(12)
    source[4] = replace(source[4], state="OPEN")
    points = calculate_indicator("wma", source, {"period": 3})
    assert all(point.candle_id != "c4" for point in points)
    after_gap = next(point for point in points if point.candle_id == "c5")
    assert after_gap.status == "INSUFFICIENT_HISTORY"
    assert after_gap.input_candle_ids == ("c5",)


def test_donchian_breakout_channel_uses_only_prior_closed_candles():
    source = candles(25)
    period = 5
    point = calculate_indicator("donchian", source, {"period": period})[-1]
    prior = source[-period-1:-1]
    assert point.status == "READY"
    assert point.values["upper"] == max(c.high for c in prior)
    assert point.values["lower"] == min(c.low for c in prior)
    assert point.values["middle"] == (point.values["upper"] + point.values["lower"]) / Decimal(2)
    assert point.input_candle_ids == tuple(f"c{i}" for i in range(19, 25))


def test_donchian_requires_full_prior_window_after_gap():
    source = candles(12)
    gapped = source[:6] + source[7:]
    points = calculate_indicator("donchian", gapped, {"period": 3})
    after_gap = next(point for point in points if point.candle_id == "c7")
    assert after_gap.status == "INSUFFICIENT_HISTORY"
    ready = next(point for point in points if point.candle_id == "c10")
    assert ready.status == "READY"
    assert ready.input_candle_ids == ("c7", "c8", "c9", "c10")

def _independent_ema(values, period):
    output = [None] * len(values)
    seed = []
    previous = None
    with localcontext() as context:
        context.prec = 50
        alpha = Decimal(2) / Decimal(period + 1)
        for index, value in enumerate(values):
            if value is None:
                seed = []
                previous = None
                continue
            if previous is None:
                seed.append(value)
                if len(seed) == period:
                    previous = sum(seed, Decimal(0)) / Decimal(period)
                    output[index] = previous
                    seed = []
            else:
                previous = alpha * value + (Decimal(1) - alpha) * previous
                output[index] = previous
    return output


@pytest.mark.parametrize("indicator", ["dema", "tema"])
def test_dema_tema_match_independent_nested_ema_goldens_and_full_lineage(indicator):
    source = candles(30)
    period = 5
    closes = [item.close for item in source]
    ema1 = _independent_ema(closes, period)
    ema2 = _independent_ema(ema1, period)
    ema3 = _independent_ema(ema2, period) if indicator == "tema" else None
    with localcontext() as context:
        context.prec = 50
        expected_raw = (
            Decimal(2) * ema1[-1] - ema2[-1]
            if indicator == "dema"
            else Decimal(3) * ema1[-1] - Decimal(3) * ema2[-1] + ema3[-1]
        )
    with localcontext() as context:
        context.prec = 28
        context.rounding = ROUND_HALF_EVEN
        expected = +expected_raw
    points = calculate_indicator(indicator, source, {"period": period})
    assert points[-1].status == "READY"
    assert points[-1].values == {"value": expected}
    assert points[-1].output_unit == "PRICE"
    assert points[-1].input_candle_ids == tuple(item.candle_id for item in source)
    first_ready = 2 * period - 2 if indicator == "dema" else 3 * period - 3
    assert points[first_ready - 1].status == "INSUFFICIENT_HISTORY"
    assert points[first_ready].status == "READY"


@pytest.mark.parametrize(("indicator", "first_ready_after_gap"), [
    ("dema", "c17"), ("tema", "c19"),
])
def test_dema_tema_reset_recursive_warmup_after_gap_and_open_candle(indicator, first_ready_after_gap):
    source = candles(25)
    source[12] = replace(source[12], state="OPEN")
    points = calculate_indicator(indicator, source, {"period": 3})
    by_id = {point.candle_id: point for point in points}
    assert "c12" not in by_id
    assert by_id["c13"].status == "INSUFFICIENT_HISTORY"
    assert by_id[first_ready_after_gap].status == "READY"
    assert by_id[first_ready_after_gap].input_candle_ids == tuple(
        f"c{i}" for i in range(13, int(first_ready_after_gap[1:]) + 1)
    )



def test_indicator_input_provenance_preserves_candle_origin():
    point = calculate_indicator("sma", candles(25), {"period": 5})[-1]
    assert point.input_provenance
    assert all(item["origin"] == "TEST_FIXTURE" for item in point.input_provenance)


def test_aroon_values_are_bounded_and_use_most_recent_equal_extreme():
    source = candles(30)
    # Force the latest candle to repeat the highest high and lowest low in the
    # 25-candle window; tie handling must select the latest occurrence.
    latest = source[-1]
    prior_high = max(item.high for item in source[-25:-1])
    prior_low = min(item.low for item in source[-25:-1])
    source[-1] = replace(latest, high=prior_high, low=prior_low)
    point = calculate_indicator("aroon", source)[-1]
    assert point.status == "READY"
    assert point.values["aroon_up"] == Decimal("100")
    assert point.values["aroon_down"] == Decimal("100")
    assert all(Decimal("0") <= value <= Decimal("100") for value in point.values.values())


def test_aroon_resets_after_candle_gap_and_rejects_invalid_period():
    source = candles(60)
    gapped = source[:30] + source[31:]
    points = calculate_indicator("aroon", gapped, {"period": 10})
    assert points[30 + 8].status == "INSUFFICIENT_HISTORY"
    assert points[30 + 9].status == "READY"
    with pytest.raises(IndicatorInputError, match="out_of_bounds"):
        calculate_indicator("aroon", source, {"period": 1})


def test_vortex_outputs_use_period_plus_one_candles_and_are_nonnegative():
    source = candles(40)
    point = calculate_indicator("vortex", source, {"period": 14})[-1]
    assert point.status == "READY"
    assert point.values["vortex_plus"] >= 0
    assert point.values["vortex_minus"] >= 0
    assert point.input_count == 15
    assert len(point.input_candle_ids) == 15


def test_vortex_gap_resets_window_and_invalid_period_fails_closed():
    source = candles(60)
    gapped = source[:20] + source[21:]
    points = calculate_indicator("vortex", gapped, {"period": 5})
    assert points[24].status == "INSUFFICIENT_HISTORY"
    assert points[25].status == "READY"
    with pytest.raises(IndicatorInputError, match="out_of_bounds"):
        calculate_indicator("vortex", source, {"period": 1})


def test_vortex_reports_no_variation_for_flat_candles():
    source = candles(20)
    flat = [
        replace(
            item, open=Decimal("100"), high=Decimal("100"),
            low=Decimal("100"), close=Decimal("100"),
        )
        for item in source
    ]
    points = calculate_indicator("vortex", flat, {"period": 5})
    assert points[-1].status == "NO_VARIATION"
    assert points[-1].values == {}


def test_linear_regression_slope_matches_exact_ols_and_bounded_lineage():
    source = candles(30)
    point = calculate_indicator("linear_regression", source, {"period": 5})[-1]
    window = [item.close for item in source[-5:]]
    x_mean = Decimal(2)
    y_mean = sum(window, Decimal(0)) / Decimal(5)
    numerator = sum(
        (Decimal(index) - x_mean) * (value - y_mean)
        for index, value in enumerate(window)
    )
    denominator = sum((Decimal(index) - x_mean) ** 2 for index in range(5))
    assert point.status == "READY"
    assert point.values == {"slope": numerator / denominator}
    assert point.output_unit == "PRICE_PER_CANDLE"
    assert point.input_candle_ids == tuple(item.candle_id for item in source[-5:])
    assert point.input_count == 5


def test_linear_regression_slope_resets_after_gap_and_rejects_invalid_period():
    source = candles(20)
    gapped = source[:10] + source[11:]
    points = calculate_indicator("linear_regression", gapped, {"period": 5})
    by_id = {point.candle_id: point for point in points}
    assert by_id["c11"].status == "INSUFFICIENT_HISTORY"
    assert by_id["c15"].status == "READY"
    assert by_id["c19"].input_candle_ids == tuple(f"c{i}" for i in range(15, 20))
    with pytest.raises(IndicatorInputError, match="out_of_bounds"):
        calculate_indicator("linear_regression", source, {"period": 1})


def test_obv_slope_uses_directional_volume_and_period_plus_one_lineage():
    source = candles(40)
    point = calculate_indicator("obv_slope", source, {"period": 5})[-1]
    assert point.status == "READY"
    assert "obv_slope" in point.values
    assert point.output_unit == "SOURCE_VOLUME_PER_CANDLE"
    assert point.input_count == 6
    assert point.input_candle_ids == tuple(item.candle_id for item in source[-6:])
    assert point.values["obv_slope"].is_finite()


def test_obv_slope_fails_closed_for_inconsistent_volume_semantics():
    source = candles(30)
    changed = replace(source[-1], volume_semantics="CONTRACTS")
    points = calculate_indicator("obv_slope", source[:-1] + [changed], {"period": 5})
    assert points[-1].status == "UNVERIFIED"
    assert points[-1].values == {}


def test_range_expansion_outputs_true_range_and_rolling_average_with_lineage():
    source = candles(40)
    point = calculate_indicator("range_expansion", source, {"period": 5})[-1]
    assert point.status == "READY"
    assert point.values["true_range"] > 0
    assert point.values["tr_sma"] > 0
    assert point.output_unit == "PRICE"
    assert point.input_count == 6
    assert point.input_candle_ids == tuple(item.candle_id for item in source[-6:])


def test_range_expansion_resets_after_gap_and_reports_zero_range():
    source = candles(30)
    gapped = source[:10] + source[11:]
    points = calculate_indicator("range_expansion", gapped, {"period": 5})
    by_id = {point.candle_id: point for point in points}
    assert by_id["c15"].status == "READY"
    flat = [replace(item, open=Decimal(100), high=Decimal(100), low=Decimal(100), close=Decimal(100)) for item in source]
    assert calculate_indicator("range_expansion", flat, {"period": 5})[-1].status == "NO_VARIATION"


def test_atr_expansion_uses_wilder_atr_and_recursive_average_lineage():
    source = candles(60)
    point = calculate_indicator("atr_expansion", source, {"period": 5})[-1]
    assert point.status == "READY"
    assert point.values["atr"] > 0
    assert point.values["atr_sma"] > 0
    assert point.output_unit == "PRICE"
    assert point.input_count == len(source)
    assert point.input_candle_ids == tuple(item.candle_id for item in source)


def test_atr_expansion_requires_two_warmup_windows_and_resets_on_gap():
    source = candles(60)
    points = calculate_indicator("atr_expansion", source, {"period": 5})
    assert points[7].status == "INSUFFICIENT_HISTORY"
    assert points[8].status == "READY"
    gapped = source[:20] + source[21:]
    after_gap = calculate_indicator("atr_expansion", gapped, {"period": 5})
    assert after_gap[20].status == "INSUFFICIENT_HISTORY"


def test_volume_oscillator_uses_fast_slow_volume_means_and_signal_lineage():
    source = candles(40)
    point = calculate_indicator(
        "volume_oscillator", source, {"fast": 3, "slow": 5, "signal": 2}
    )[-1]
    fast = sum((item.volume for item in source[-3:]), Decimal(0)) / Decimal(3)
    slow = sum((item.volume for item in source[-5:]), Decimal(0)) / Decimal(5)
    assert point.status == "READY"
    assert point.values["volume_osc"] == (fast - slow) / slow * Decimal(100)
    assert point.values["signal"].is_finite()
    assert point.output_unit == "PERCENT"
    assert point.input_count == 6
    assert point.input_candle_ids == tuple(item.candle_id for item in source[-6:])


def test_volume_oscillator_rejects_inconsistent_volume_semantics_and_bad_period_order():
    source = candles(40)
    changed = replace(source[-1], volume_semantics="CONTRACTS")
    points = calculate_indicator(
        "volume_oscillator", source[:-1] + [changed],
        {"fast": 3, "slow": 5, "signal": 2},
    )
    assert points[-1].status == "INSUFFICIENT_HISTORY"
    with pytest.raises(IndicatorInputError, match="volume_oscillator_fast_must_be_less_than_slow"):
        calculate_indicator("volume_oscillator", source, {"fast": 5, "slow": 3, "signal": 2})


def test_accumulation_distribution_slope_uses_money_flow_volume_and_lineage():
    source = candles(40)
    point = calculate_indicator("ad_slope", source, {"period": 5})[-1]
    assert point.status == "READY"
    assert "ad_slope" in point.values
    assert point.output_unit == "SOURCE_VOLUME_PER_CANDLE"
    assert point.input_count == len(source)
    assert point.input_candle_ids == tuple(item.candle_id for item in source)
    assert point.values["ad_slope"].is_finite()


def test_accumulation_distribution_slope_rejects_inconsistent_volume_units():
    source = candles(30)
    changed = replace(source[-1], volume_unit="CONTRACT")
    points = calculate_indicator("ad_slope", source[:-1] + [changed], {"period": 5})
    assert points[-1].status == "UNVERIFIED"
    assert points[-1].values == {}


def test_ppo_uses_percentage_difference_of_fast_and_slow_ema_with_signal():
    source = candles(80)
    params = {"fast": 5, "slow": 12, "signal": 4}
    point = calculate_indicator("ppo", source, params)[-1]
    fast = calculate_indicator("ema", source, {"period": 5})[-1].values["value"]
    slow = calculate_indicator("ema", source, {"period": 12})[-1].values["value"]
    assert point.status == "READY"
    # The EMA points are serialized at 28 digits; PPO is computed from the
    # unrounded internal EMA series, so compare within the serialization unit.
    expected_ppo = Decimal(100) * (fast - slow) / slow
    assert abs(point.values["ppo"] - expected_ppo) <= Decimal("1e-25")
    assert point.values["signal"].is_finite()
    assert point.output_unit == "PERCENT"
    assert point.input_count == len(source)
    assert point.input_candle_ids == tuple(item.candle_id for item in source)


def test_ppo_signal_requires_full_warmup_and_restarts_after_gap():
    source = candles(60)
    params = {"fast": 5, "slow": 12, "signal": 4}
    points = calculate_indicator("ppo", source, params)
    assert points[13].status == "INSUFFICIENT_HISTORY"
    assert points[14].status == "READY"
    gapped = source[:30] + source[31:]
    after_gap = calculate_indicator("ppo", gapped, params)
    assert after_gap[30].status == "INSUFFICIENT_HISTORY"
    assert after_gap[-1].status == "READY"


def test_ppo_rejects_invalid_fast_slow_order():
    with pytest.raises(IndicatorInputError, match="ppo_fast_must_be_less_than_slow"):
        calculate_indicator("ppo", candles(60), {"fast": 12, "slow": 5, "signal": 4})



def test_trix_is_percent_rate_of_change_of_triple_ema():
    source = candles(55)
    period = 5
    points = calculate_indicator("trix", source, {"period": period})

    def ema(values):
        result = [None] * len(values)
        alpha = Decimal(2) / Decimal(period + 1)
        for index in range(period - 1, len(values)):
            window = values[index - period + 1:index + 1]
            if any(value is None for value in window):
                continue
            if index == period - 1 or result[index - 1] is None:
                result[index] = sum(window, Decimal(0)) / Decimal(period)
            else:
                result[index] = alpha * values[index] + (Decimal(1) - alpha) * result[index - 1]
        return result

    first = ema([item.close for item in source])
    second = ema(first)
    third = ema(second)
    expected = Decimal(100) * (third[13] - third[12]) / third[12]

    assert points[12].status == "INSUFFICIENT_HISTORY"
    assert points[13].status == "READY"
    assert points[13].output_unit == "PERCENT"
    # TRIX uses the full-precision internal EMA chain; IndicatorPoint values\n    # are serialized to the engine output precision. Compare within that unit.\n    assert abs(points[13].values["value"] - expected) <= Decimal("1e-25")


def test_trix_recursive_lineage_and_gap_reset():
    source = candles(60)
    points = calculate_indicator("trix", source, {"period": 5})
    assert points[-1].input_count == 60
    gapped = source[:30] + source[31:]
    reset = calculate_indicator("trix", gapped, {"period": 5})
    assert reset[30].status == "INSUFFICIENT_HISTORY"
    assert reset[-1].input_count == 29


def test_trix_rejects_invalid_period():
    with pytest.raises(IndicatorInputError, match="period_out_of_bounds"):
        calculate_indicator("trix", candles(), {"period": 1})



def test_dpo_uses_displaced_close_minus_current_sma_and_exact_lineage():
    source = candles(60)
    period = 20
    displacement = period // 2 + 1
    points = calculate_indicator("dpo", source, {"period": period})
    index = period - 1 + displacement
    average = sum((item.close for item in source[index - period + 1:index + 1]), Decimal(0)) / Decimal(period)
    expected = source[index - displacement].close - average
    point = points[index]
    assert point.status == "READY"
    assert point.values["value"] == expected
    assert point.output_unit == "PRICE"
    assert point.input_count == period
    assert point.input_candle_ids == tuple(item.candle_id for item in source[index - period + 1:index + 1])


def test_dpo_resets_after_gap_and_rejects_invalid_period():
    source = candles(70)
    gapped = source[:35] + source[36:]
    points = calculate_indicator("dpo", gapped, {"period": 20})
    after_gap = next(point for point in points if point.candle_id == "c36")
    assert after_gap.status == "INSUFFICIENT_HISTORY"
    with pytest.raises(IndicatorInputError, match="period_out_of_bounds"):
        calculate_indicator("dpo", source, {"period": 1})



def test_awesome_oscillator_uses_median_price_fast_slow_sma_difference():
    source = candles(60)
    params = {"fast": 5, "slow": 34}
    point = calculate_indicator("awesome_oscillator", source, params)[-1]
    median = [(item.high + item.low) / Decimal(2) for item in source]
    fast = sum(median[-5:], Decimal(0)) / Decimal(5)
    slow = sum(median[-34:], Decimal(0)) / Decimal(34)
    assert point.status == "READY"
    # Engine outputs are rounded to 28 significant digits after a 60-digit calculation.
    assert abs(point.values["value"] - (fast - slow)) <= Decimal("1e-25")
    assert point.output_unit == "PRICE"
    assert point.input_count == 34
    assert point.input_candle_ids == tuple(item.candle_id for item in source[-34:])


def test_awesome_oscillator_restarts_after_gap_and_rejects_period_order():
    source = candles(80)
    gapped = source[:40] + source[41:]
    points = calculate_indicator("awesome_oscillator", gapped)
    after_gap = next(point for point in points if point.candle_id == "c41")
    assert after_gap.status == "INSUFFICIENT_HISTORY"
    with pytest.raises(IndicatorInputError, match="awesome_oscillator_fast_must_be_less_than_slow"):
        calculate_indicator("awesome_oscillator", source, {"fast": 34, "slow": 5})



def test_fisher_transform_emits_recursive_value_and_previous_value_trigger():
    source = candles(50)
    points = calculate_indicator("fisher", source, {"period": 10})
    assert points[9].status == "INSUFFICIENT_HISTORY"
    assert points[10].status == "READY"
    assert points[10].output_unit == "DIMENSIONLESS"
    median = [(item.high + item.low) / Decimal(2) for item in source]
    smoothed = Decimal(0)
    previous_fisher = None
    for index in range(9, 10):
        window = median[index - 9:index + 1]
        normalized = Decimal(2) * (
            (median[index] - min(window)) / (max(window) - min(window)) - Decimal("0.5")
        )
        smoothed = Decimal("0.33") * normalized + Decimal("0.67") * smoothed
        smoothed = min(Decimal("0.999"), max(Decimal("-0.999"), smoothed))
        fisher_value = (
            Decimal("0.5") * ((Decimal(1) + smoothed) / (Decimal(1) - smoothed)).ln()
            + Decimal("0.5") * (previous_fisher or Decimal(0))
        )
        previous_fisher = fisher_value
    assert abs(points[10].values["trigger"] - previous_fisher) <= Decimal("1e-25")
    assert points[-1].input_count == len(source)
    assert points[-1].input_candle_ids == tuple(item.candle_id for item in source)


def test_fisher_transform_gap_resets_recursive_state_and_flat_range_fails_closed():
    source = candles(60)
    gapped = source[:30] + source[31:]
    points = calculate_indicator("fisher", gapped, {"period": 10})
    after_gap = next(point for point in points if point.candle_id == "c31")
    assert after_gap.status == "INSUFFICIENT_HISTORY"
    flat = [
        replace(item, open=Decimal("100"), high=Decimal("100"),
                low=Decimal("100"), close=Decimal("100"))
        for item in source
    ]
    flat_points = calculate_indicator("fisher", flat, {"period": 10})
    assert flat_points[9].status == "NO_VARIATION"
    assert flat_points[10].status == "NO_VARIATION"


def test_fisher_transform_rejects_invalid_period():
    with pytest.raises(IndicatorInputError, match="period_out_of_bounds"):
        calculate_indicator("fisher", candles(), {"period": 1})



def test_ultimate_oscillator_matches_weighted_buying_pressure_formula_and_lineage():
    source = candles(60)
    params = {"short": 7, "medium": 14, "long": 28}
    point = calculate_indicator("ultimate_oscillator", source, params)[-1]

    buying_pressure = []
    true_ranges = []
    for index, candle in enumerate(source):
        previous_close = source[index - 1].close if index else candle.close
        true_low = min(candle.low, previous_close)
        true_high = max(candle.high, previous_close)
        buying_pressure.append(candle.close - true_low)
        true_ranges.append(true_high - true_low)

    index = len(source) - 1
    averages = []
    for period in (7, 14, 28):
        bp = sum(buying_pressure[index - period + 1:index + 1], Decimal(0))
        tr = sum(true_ranges[index - period + 1:index + 1], Decimal(0))
        averages.append(bp / tr)
    expected = Decimal(100) * (
        Decimal(4) * averages[0] + Decimal(2) * averages[1] + averages[2]
    ) / Decimal(7)

    assert point.status == "READY"
    assert abs(point.values["uo"] - expected) <= Decimal("1e-25")
    assert point.output_unit == "INDEX_0_100"
    assert Decimal(0) <= point.values["uo"] <= Decimal(100)
    assert point.input_count == 29
    assert point.input_candle_ids == tuple(item.candle_id for item in source[-29:])


def test_ultimate_oscillator_gap_flat_range_and_period_order():
    source = candles(70)
    gapped = source[:35] + source[36:]
    points = calculate_indicator("ultimate_oscillator", gapped)
    after_gap = next(point for point in points if point.candle_id == "c36")
    assert after_gap.status == "INSUFFICIENT_HISTORY"

    flat = [
        replace(item, open=Decimal("100"), high=Decimal("100"),
                low=Decimal("100"), close=Decimal("100"))
        for item in source
    ]
    flat_points = calculate_indicator("ultimate_oscillator", flat)
    assert flat_points[27].status == "NO_VARIATION"

    with pytest.raises(IndicatorInputError, match="ultimate_oscillator_period_order_invalid"):
        calculate_indicator(
            "ultimate_oscillator", source, {"short": 14, "medium": 7, "long": 28}
        )



def test_force_index_uses_ema_of_close_change_times_source_volume():
    source = candles(30)
    period = 3
    point = calculate_indicator("force_index", source, {"period": period})[3]
    raw = [
        (source[i].close - source[i - 1].close) * source[i].volume
        for i in range(1, 4)
    ]
    expected = sum(raw, Decimal(0)) / Decimal(period)
    assert point.status == "READY"
    assert point.values["force"] == expected
    assert point.output_unit == "PRICE_TIMES_SOURCE_VOLUME"
    assert point.input_count == 4
    assert point.input_candle_ids == tuple(item.candle_id for item in source[:4])


def test_force_index_volume_semantics_mismatch_fails_closed_and_gap_resets():
    source = candles(50)
    mixed = list(source)
    mixed[20] = replace(mixed[20], volume_unit="USD", volume_semantics="QUOTE_NOTIONAL")
    points = calculate_indicator("force_index", mixed, {"period": 3})
    assert points[20].status == "UNVERIFIED"
    assert points[21].status == "INSUFFICIENT_HISTORY"

    gapped = source[:25] + source[26:]
    reset = calculate_indicator("force_index", gapped, {"period": 3})
    after_gap = next(point for point in reset if point.candle_id == "c26")
    assert after_gap.status == "INSUFFICIENT_HISTORY"
    ready_again = next(point for point in reset if point.candle_id == "c29")
    assert ready_again.status == "READY"



def test_kst_uses_four_weighted_smoothed_roc_components_and_signal():
    source = candles(100)
    points = calculate_indicator("kst", source)
    assert points[51].status == "INSUFFICIENT_HISTORY"
    point = points[52]
    assert point.status == "READY"
    assert point.output_unit == "PERCENT"
    closes = [item.close for item in source]
    components = []
    for roc_period, smooth_period in ((10, 10), (15, 10), (20, 10), (30, 15)):
        roc = [None] * len(closes)
        for index in range(roc_period, len(closes)):
            roc[index] = Decimal(100) * (
                closes[index] - closes[index - roc_period]
            ) / closes[index - roc_period]
        smoothed = [None] * len(closes)
        for index in range(roc_period + smooth_period - 1, len(closes)):
            window = roc[index - smooth_period + 1:index + 1]
            smoothed[index] = sum(window, Decimal(0)) / Decimal(smooth_period)
        components.append(smoothed)
    kst_series = [None] * len(closes)
    for index in range(len(closes)):
        values = [series[index] for series in components]
        if all(value is not None for value in values):
            kst_series[index] = values[0] + 2 * values[1] + 3 * values[2] + 4 * values[3]
    expected_signal = sum(kst_series[44:53], Decimal(0)) / Decimal(9)
    assert abs(point.values["signal"] - expected_signal) <= Decimal("1e-25")
    assert abs(point.values["kst"] - kst_series[52]) <= Decimal("1e-25")
    assert point.input_count == 53
    assert point.input_candle_ids == tuple(item.candle_id for item in source[:53])


def test_kst_lineage_resets_after_gap_and_rejects_invalid_roc_order():
    source = candles(120)
    gapped = source[:70] + source[71:]
    points = calculate_indicator("kst", gapped)
    after_gap = next(point for point in points if point.candle_id == "c71")
    assert after_gap.status == "INSUFFICIENT_HISTORY"
    with pytest.raises(IndicatorInputError, match="kst_roc_period_order_invalid"):
        calculate_indicator("kst", source, {"roc1": 20, "roc2": 15})
