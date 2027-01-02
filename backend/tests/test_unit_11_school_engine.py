from datetime import datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace

import pytest

from radar.analytics.indicators import calculate_indicator
from radar.analytics.timeframes import Candle

from radar.schools.engine import (
    SCHOOL_CATALOGUE, SchoolInputError, evaluate_school,
    evaluate_school_catalogue,
)

UTC = timezone.utc
AS_OF = datetime(2027, 1, 1, tzinfo=UTC)


def point(indicator_id, values, *, candle_id="c-1", status="READY",
          evaluated_at=AS_OF, parameters=None, market_id="BTC-USDT",
          timeframe="5m", formula_version="1", evidence=("c-1",)):
    return SimpleNamespace(
        indicator_id=indicator_id, values=values, candle_id=candle_id,
        market_id=market_id, timeframe=timeframe, status=status,
        evaluated_at=evaluated_at, parameters=parameters if parameters is not None else {
            "sma": {"period": 20}, "ema": {"period": 20}, "rsi": {"period": 14},
            "roc": {"period": 12}, "macd": {"fast": 12, "slow": 26, "signal": 9},
            "adx": {"period": 14}, "stochastic": {"period": 14, "smooth_k": 3, "smooth_d": 3},
            "williams_r": {"period": 14}, "cci": {"period": 20},
            "mfi": {"period": 14}, "cmf": {"period": 20},
            "dema": {"period": 20}, "tema": {"period": 20}, "wma": {"period": 20},
            "stoch_rsi": {"rsi_period": 14, "period": 14, "smooth_k": 3, "smooth_d": 3},
            "ichimoku": {"conversion": 9, "base": 26, "span_b": 52},
        }.get(indicator_id, {}),
        formula_id=f"radar.indicator.{indicator_id}",
        formula_version=formula_version, input_candle_ids=evidence,
        source_id="fixture-source", source_ts=evaluated_at,
        received_at=evaluated_at, interval_end=evaluated_at,
        input_count=len(evidence),
        input_provenance=tuple({
            "source_ts": evaluated_at, "received_at": evaluated_at,
            "evaluated_at": evaluated_at, "interval_end": evaluated_at,
            "state": "CLOSED", "market_id": market_id, "source_id": "fixture-source",
            "data_state": "TEST_FIXTURE", "capability_status": "UNTESTED",
            "origin": "TEST_FIXTURE",
        } for _ in evidence),
    )

def test_catalogue_has_sixteen_explicit_versioned_foundation_schools():
    assert len(SCHOOL_CATALOGUE) == 16
    assert len({item.school_id for item in SCHOOL_CATALOGUE}) == 16
    assert all(item.version == "1.0.0" and item.evaluator_id for item in SCHOOL_CATALOGUE)


def test_sma_alignment_requires_both_periods_on_same_candle():
    evidence = [
        point("sma", {"value": Decimal("105")}, parameters={"period": 20}),
        point("sma", {"value": Decimal("100")}, parameters={"period": 50}),
    ]
    result = evaluate_school("prototype.trend.sma_alignment", evidence, as_of=AS_OF,
                             market_id="BTC-USDT", timeframe="5m", candle_id="c-1")
    assert result.status == "READY"
    assert result.interpretation == "FAST_ABOVE_SLOW"
    assert result.confidence_state == "EVIDENCE_PRESENT_UNCALIBRATED"
    assert result.evidence_ids == ("c-1",)


def test_sma_alignment_fails_closed_when_required_period_missing():
    evidence = [point("sma", {"value": Decimal("105")}, parameters={"period": 20})]
    result = evaluate_school("prototype.trend.sma_alignment", evidence, as_of=AS_OF, candle_id="c-1")
    assert result.status == "INSUFFICIENT_HISTORY"
    assert result.interpretation is None
    assert result.missing_inputs == ("sma:50",)


@pytest.mark.parametrize("value,expected", [
    ("75", "OVERBOUGHT_ZONE"), ("25", "OVERSOLD_ZONE"), ("50", "MID_RANGE"),
])
def test_rsi_zone_is_descriptive_not_trade_instruction(value, expected):
    result = evaluate_school("prototype.momentum.rsi_zone",
        [point("rsi", {"value": Decimal(value)})], as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == expected
    assert "zone_labels_are_descriptive_not_entry_signals" in result.limitations


@pytest.mark.parametrize("value,expected", [
    ("1.2", "POSITIVE"), ("-0.5", "NEGATIVE"), ("0", "FLAT"),
])
def test_roc_direction_uses_decimal_sign(value, expected):
    result = evaluate_school("prototype.momentum.roc_direction",
        [point("roc", {"value": Decimal(value)})], as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == expected


def test_macd_mixed_configuration_is_not_forced_into_direction():
    result = evaluate_school("prototype.momentum.macd_state", [point("macd", {
        "macd": Decimal("2"), "signal": Decimal("1"), "histogram": Decimal("-1")
    })], as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == "MIXED_CONFIGURATION"


def test_adx_reports_strength_not_direction():
    result = evaluate_school("prototype.trend.adx_strength",
        [point("adx", {"adx": Decimal("30")})], as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == "TREND_STRENGTH_THRESHOLD_MET"
    assert "strength_is_not_direction" in result.limitations


def test_future_evidence_is_not_used():
    future = datetime(2027, 1, 1, 0, 1, tzinfo=UTC)
    result = evaluate_school("prototype.momentum.rsi_zone",
        [point("rsi", {"value": Decimal("80")}, evaluated_at=future)],
        as_of=AS_OF, candle_id="c-1")
    assert result.status == "INSUFFICIENT_HISTORY"
    assert result.interpretation is None


def test_non_ready_or_unversioned_indicator_is_not_used():
    result = evaluate_school("prototype.momentum.rsi_zone", [
        point("rsi", {"value": Decimal("80")}, status="UNVERIFIED"),
        point("rsi", {"value": Decimal("80")}, formula_version="2"),
    ], as_of=AS_OF, candle_id="c-1")
    assert result.status == "INSUFFICIENT_HISTORY"


def test_duplicate_candidate_evidence_is_rejected():
    evidence = [point("rsi", {"value": Decimal("50")}),
                point("rsi", {"value": Decimal("55")})]
    with pytest.raises(SchoolInputError, match="ambiguous_rsi"):
        evaluate_school("prototype.momentum.rsi_zone", evidence, as_of=AS_OF, candle_id="c-1")


def test_invalid_numeric_evidence_is_rejected():
    with pytest.raises(SchoolInputError, match="rsi_value_invalid"):
        evaluate_school("prototype.momentum.rsi_zone",
            [point("rsi", {"value": Decimal("NaN")})], as_of=AS_OF, candle_id="c-1")


def test_naive_as_of_and_unknown_school_are_rejected():
    with pytest.raises(SchoolInputError, match="timezone_aware"):
        evaluate_school("prototype.momentum.rsi_zone", [], as_of=datetime(2027, 1, 1))
    with pytest.raises(SchoolInputError, match="not_registered"):
        evaluate_school("unknown.school", [], as_of=AS_OF)


def test_catalogue_keeps_contradictory_findings_separate():
    evidence = [point("rsi", {"value": Decimal("75")}),
                point("roc", {"value": Decimal("-1")})]
    results = evaluate_school_catalogue(evidence, as_of=AS_OF, candle_id="c-1")
    by_id = {item.school_id: item for item in results}
    assert by_id["prototype.momentum.rsi_zone"].interpretation == "OVERBOUGHT_ZONE"
    assert by_id["prototype.momentum.roc_direction"].interpretation == "NEGATIVE"
    assert len(results) == len(SCHOOL_CATALOGUE)


def test_all_school_results_withhold_freshness_and_production_eligibility():
    result = evaluate_school("prototype.momentum.rsi_zone",
        [point("rsi", {"value": Decimal("55")})], as_of=AS_OF, candle_id="c-1")
    assert result.freshness == "UNASSESSED"
    assert result.production_eligible is False
    assert "school_thresholds_are_research_defaults_owner_approval_required" in result.limitations


def test_future_received_timestamp_is_rejected_even_if_evaluation_time_is_old():
    item = point("rsi", {"value": Decimal("80")})
    item.received_at = datetime(2027, 1, 1, 0, 1, tzinfo=UTC)
    item.input_provenance = ({
        "source_ts": AS_OF, "received_at": item.received_at,
        "evaluated_at": AS_OF, "interval_end": AS_OF,
    },)
    result = evaluate_school("prototype.momentum.rsi_zone", [item], as_of=AS_OF, candle_id="c-1")
    assert result.status == "INSUFFICIENT_HISTORY"


def test_missing_input_provenance_fails_closed():
    item = point("rsi", {"value": Decimal("80")})
    item.input_provenance = ()
    result = evaluate_school("prototype.momentum.rsi_zone", [item], as_of=AS_OF, candle_id="c-1")
    assert result.status == "INSUFFICIENT_HISTORY"


def test_adx_uses_unit10_adx_field_not_generic_value():
    result = evaluate_school("prototype.trend.adx_strength", [
        point("adx", {"adx": Decimal("20"), "plus_di": Decimal("40"),
                      "minus_di": Decimal("10")})
    ], as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == "TREND_STRENGTH_THRESHOLD_NOT_MET"


def test_school_result_exports_auditable_source_and_formula_lineage():
    result = evaluate_school("prototype.momentum.rsi_zone",
        [point("rsi", {"value": Decimal("55")})], as_of=AS_OF, candle_id="c-1")
    payload = result.as_dict()
    assert payload["source_ids"] == ["fixture-source"]
    assert payload["formula_ids"] == ["radar.indicator.rsi"]
    assert payload["freshness"] == "UNASSESSED"
    assert payload["production_eligible"] is False


def unit10_closed_candles(count=70):
    base = datetime(2026, 1, 1, tzinfo=UTC)
    result = []
    for index in range(count):
        start = base + timedelta(minutes=5 * index)
        close = Decimal("100") + Decimal(index) / Decimal("5") + Decimal(index % 4) * Decimal("0.7")
        open_price = close - Decimal("0.3")
        result.append(Candle(
            candle_id=f"real-contract-{index}", market_id="BTC-USDT",
            source_id="fixture-source", market_type="SPOT", contract_id=None,
            quote_currency="USDT", timeframe="5m", start=start,
            end=start + timedelta(minutes=5), open=open_price,
            high=max(open_price, close) + Decimal("1.1"),
            low=min(open_price, close) - Decimal("0.9"), close=close,
            volume=Decimal(index + 1), volume_unit="BTC",
            volume_semantics="BASE_ASSET", state="CLOSED", kind="NATIVE",
            origin="TEST_FIXTURE", data_state="TEST_FIXTURE",
            capability_status="UNTESTED", source_ts=start + timedelta(minutes=4),
            received_at=start + timedelta(minutes=4),
            evaluated_at=start + timedelta(minutes=5),
        ))
    return result


def test_school_engine_accepts_actual_unit10_indicator_points():
    candles = unit10_closed_candles()
    sma20 = calculate_indicator("sma", candles, {"period": 20})[-1]
    sma50 = calculate_indicator("sma", candles, {"period": 50})[-1]
    as_of = candles[-1].end
    result = evaluate_school(
        "prototype.trend.sma_alignment", [sma20, sma50], as_of=as_of,
        market_id="BTC-USDT", timeframe="5m", candle_id=candles[-1].candle_id,
    )
    assert result.status == "READY"
    assert result.source_ids == ("fixture-source",)
    assert set(result.formula_ids) == {"radar.indicator.sma"}
    assert result.evidence_ids
    assert result.input_count > 0
    assert result.data_states == ("TEST_FIXTURE",)
    assert result.capability_statuses == ("UNTESTED",)
    assert result.origin_states == ("TEST_FIXTURE",)
    assert result.freshness == "UNASSESSED"
    assert result.production_eligible is False


def test_ema_alignment_is_a_distinct_trend_method():
    evidence = [
        point("ema", {"value": Decimal("105")}, parameters={"period": 20}),
        point("ema", {"value": Decimal("100")}, parameters={"period": 50}),
    ]
    result = evaluate_school("prototype.trend.ema_alignment", evidence, as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == "FAST_ABOVE_SLOW"
    assert result.school_id == "prototype.trend.ema_alignment"


def test_stochastic_zone_preserves_line_relation():
    result = evaluate_school("prototype.momentum.stochastic_zone", [
        point("stochastic", {"percent_k": Decimal("85"), "percent_d": Decimal("80")})
    ], as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == "OVERBOUGHT_ZONE:K_ABOVE_D"


@pytest.mark.parametrize("value,expected", [
    ("-90", "OVERSOLD_ZONE"), ("-10", "OVERBOUGHT_ZONE"), ("-50", "MID_RANGE"),
])
def test_williams_r_zones(value, expected):
    result = evaluate_school("prototype.momentum.williams_r_zone",
        [point("williams_r", {"value": Decimal(value)})], as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == expected


@pytest.mark.parametrize("value,expected", [
    ("120", "POSITIVE_EXTREME"), ("-120", "NEGATIVE_EXTREME"), ("0", "CENTRAL_RANGE"),
])
def test_cci_zones(value, expected):
    result = evaluate_school("prototype.momentum.cci_zone",
        [point("cci", {"value": Decimal(value)})], as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == expected


def test_mfi_zones_use_verified_volume_contract_but_remain_research_only():
    result = evaluate_school("prototype.volume.mfi_zone",
        [point("mfi", {"value": Decimal("85")})], as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == "OVERBOUGHT_ZONE"
    assert "80_20_zones_require_verified_volume_semantics" in result.limitations


@pytest.mark.parametrize("value,expected", [
    ("0.25", "POSITIVE_FLOW"), ("-0.25", "NEGATIVE_FLOW"), ("0", "NEUTRAL_FLOW"),
])
def test_cmf_flow_sign(value, expected):
    result = evaluate_school("prototype.volume.cmf_flow",
        [point("cmf", {"value": Decimal(value)})], as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == expected


def test_school_rejects_non_default_parameter_variants_for_versioned_rule():
    item = point("rsi", {"value": Decimal("75")}, parameters={"period": 21})
    result = evaluate_school("prototype.momentum.rsi_zone", [item], as_of=AS_OF, candle_id="c-1")
    assert result.status == "INSUFFICIENT_HISTORY"


@pytest.mark.parametrize("indicator,school_id", [
    ("dema", "prototype.trend.dema_alignment"),
    ("tema", "prototype.trend.tema_alignment"),
    ("wma", "prototype.trend.wma_alignment"),
])
def test_distinct_moving_average_families_require_20_and_50_periods(indicator, school_id):
    evidence = [
        point(indicator, {"value": Decimal("105")}, parameters={"period": 20}),
        point(indicator, {"value": Decimal("100")}, parameters={"period": 50}),
    ]
    result = evaluate_school(school_id, evidence, as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == "FAST_ABOVE_SLOW"


def test_stoch_rsi_keeps_its_own_indicator_semantics():
    result = evaluate_school("prototype.momentum.stoch_rsi_state", [
        point("stoch_rsi", {"percent_k": Decimal("15"), "percent_d": Decimal("20")})
    ], as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == "OVERSOLD_ZONE:K_BELOW_D"


def test_ichimoku_reports_line_and_projected_cloud_separately():
    result = evaluate_school("prototype.trend.ichimoku_structure", [
        point("ichimoku", {
            "tenkan": Decimal("110"), "kijun": Decimal("105"),
            "span_a": Decimal("108"), "span_b": Decimal("102"),
        })
    ], as_of=AS_OF, candle_id="c-1")
    assert result.interpretation == "TENKAN_ABOVE_KIJUN:BULLISH_CLOUD"
    assert "cloud_is_forward_projected_not_current_price_position" in result.limitations


def test_school_result_preserves_fixture_and_unverified_capability_labels():
    result = evaluate_school("prototype.momentum.rsi_zone",
        [point("rsi", {"value": Decimal("55")})], as_of=AS_OF, candle_id="c-1")
    assert result.data_states == ("TEST_FIXTURE",)
    assert result.capability_statuses == ("UNTESTED",)
    assert result.origin_states == ("TEST_FIXTURE",)
    assert result.production_eligible is False


def test_open_or_cross_market_provenance_fails_closed():
    open_point = point("rsi", {"value": Decimal("55")})
    open_point.input_provenance = ({
        "source_ts": AS_OF, "received_at": AS_OF, "evaluated_at": AS_OF,
        "interval_end": AS_OF, "state": "OPEN", "market_id": "BTC-USDT",
        "source_id": "fixture-source", "data_state": "TEST_FIXTURE",
        "capability_status": "UNTESTED", "origin": "TEST_FIXTURE",
    },)
    result = evaluate_school("prototype.momentum.rsi_zone", [open_point], as_of=AS_OF, candle_id="c-1")
    assert result.status == "INSUFFICIENT_HISTORY"

    mixed = point("rsi", {"value": Decimal("55")})
    mixed.input_provenance = ({
        "source_ts": AS_OF, "received_at": AS_OF, "evaluated_at": AS_OF,
        "interval_end": AS_OF, "state": "CLOSED", "market_id": "ETH-USDT",
        "source_id": "fixture-source", "data_state": "TEST_FIXTURE",
        "capability_status": "UNTESTED", "origin": "TEST_FIXTURE",
    },)
    result = evaluate_school("prototype.momentum.rsi_zone", [mixed], as_of=AS_OF, candle_id="c-1")
    assert result.status == "INSUFFICIENT_HISTORY"
