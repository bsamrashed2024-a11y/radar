"""Deterministic, explainable school rules.

These evaluators are pure semantic rules. Callers MUST first pass the matching
SchoolDefinition and SchoolEvidence through evaluate_school_inputs; this module
does not bypass freshness, market identity, or closed-candle eligibility gates.
All thresholds are explicit rule boundaries, not probabilities or forecasts.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Mapping


class SchoolSignalError(ValueError):
    """Raised when a school signal is missing or malformed."""


@dataclass(frozen=True, slots=True)
class SchoolSignal:
    school_id: str
    version: str
    status: str
    finding: str
    reasons: tuple[str, ...]
    observed_values: tuple[tuple[str, str], ...]


@dataclass(frozen=True, slots=True)
class SchoolRule:
    school_id: str
    version: str
    required_values: tuple[str, ...]


SCHOOL_RULES: tuple[SchoolRule, ...] = (
    SchoolRule("trend.ema_alignment", "1", ("ema_fast", "ema_slow", "close")),
    SchoolRule("momentum.rsi_regime", "1", ("rsi",)),
    SchoolRule("momentum.macd_state", "1", ("macd", "signal", "histogram")),
    SchoolRule("volatility.bollinger_position", "1", ("close", "upper", "middle", "lower")),
    SchoolRule("volatility.atr_regime", "1", ("atr", "close")),
    SchoolRule("trend.adx_strength", "1", ("adx", "plus_di", "minus_di")),
    SchoolRule("momentum.stochastic_regime", "1", ("percent_k", "percent_d")),
    SchoolRule("momentum.cci_regime", "1", ("cci",)),
    SchoolRule("momentum.roc_direction", "1", ("roc",)),
    SchoolRule("momentum.williams_r_regime", "1", ("williams_r",)),
    SchoolRule("volatility.keltner_position", "1", ("close", "upper", "middle", "lower")),
    SchoolRule("trend.ichimoku_cloud_position", "1", ("close", "span_a", "span_b")),
    SchoolRule("trend.ichimoku_conversion_base", "1", ("tenkan", "kijun")),
    SchoolRule("momentum.stoch_rsi_regime", "1", ("percent_k", "percent_d")),
    SchoolRule("volume.mfi_regime", "1", ("mfi",)),
    SchoolRule("volume.cmf_flow", "1", ("cmf",)),
    SchoolRule("volume.vwap_position", "1", ("close", "vwap")),
    SchoolRule("volume.participation_vs_average", "1", ("volume", "volume_sma")),
)
_RULES = {rule.school_id: rule for rule in SCHOOL_RULES}


def _decimal_values(rule: SchoolRule, values: Mapping[str, Decimal | str | int]) -> dict[str, Decimal]:
    if not isinstance(values, Mapping):
        raise SchoolSignalError("values_must_be_mapping")
    parsed: dict[str, Decimal] = {}
    for key in rule.required_values:
        if key not in values:
            raise SchoolSignalError(f"required_value_missing:{key}")
        try:
            value = values[key] if isinstance(values[key], Decimal) else Decimal(str(values[key]))
        except (InvalidOperation, TypeError, ValueError) as exc:
            raise SchoolSignalError(f"value_invalid:{key}") from exc
        if not value.is_finite():
            raise SchoolSignalError(f"value_non_finite:{key}")
        parsed[key] = value
    return parsed


def evaluate_school_signal(
    school_id: str,
    values: Mapping[str, Decimal | str | int],
    *,
    input_status: str = "READY",
) -> SchoolSignal:
    """Evaluate one categorical school finding after evidence eligibility passes."""
    rule = _RULES.get(school_id)
    if rule is None:
        raise SchoolSignalError("unknown_school_id")
    if input_status != "READY":
        return SchoolSignal(school_id, rule.version, "BLOCKED", "UNAVAILABLE",
                            (f"input_status:{input_status}",), ())
    data = _decimal_values(rule, values)
    reasons: tuple[str, ...]
    finding: str

    if school_id == "trend.ema_alignment":
        if data["ema_fast"] > data["ema_slow"] and data["close"] > data["ema_fast"]:
            finding, reasons = "BULLISH_ALIGNMENT", ("ema_fast_above_slow", "close_above_fast_ema")
        elif data["ema_fast"] < data["ema_slow"] and data["close"] < data["ema_fast"]:
            finding, reasons = "BEARISH_ALIGNMENT", ("ema_fast_below_slow", "close_below_fast_ema")
        else:
            finding, reasons = "MIXED_ALIGNMENT", ("ema_alignment_not_confirmed",)
    elif school_id == "momentum.rsi_regime":
        rsi = data["rsi"]
        if rsi > 70:
            finding, reasons = "OVERBOUGHT_ZONE", ("rsi_above_70",)
        elif rsi < 30:
            finding, reasons = "OVERSOLD_ZONE", ("rsi_below_30",)
        elif rsi > 50:
            finding, reasons = "POSITIVE_MOMENTUM", ("rsi_between_50_and_70",)
        elif rsi < 50:
            finding, reasons = "NEGATIVE_MOMENTUM", ("rsi_between_30_and_50",)
        else:
            finding, reasons = "NEUTRAL_MOMENTUM", ("rsi_at_50",)
        if rsi < 0 or rsi > 100:
            raise SchoolSignalError("rsi_out_of_range")
    elif school_id == "momentum.macd_state":
        if data["macd"] > data["signal"] and data["histogram"] > 0:
            finding, reasons = "BULLISH_MOMENTUM", ("macd_above_signal", "positive_histogram")
        elif data["macd"] < data["signal"] and data["histogram"] < 0:
            finding, reasons = "BEARISH_MOMENTUM", ("macd_below_signal", "negative_histogram")
        else:
            finding, reasons = "MIXED_MOMENTUM", ("macd_confirmation_mixed",)
    elif school_id == "volatility.bollinger_position":
        if not data["lower"] <= data["middle"] <= data["upper"]:
            raise SchoolSignalError("bollinger_band_order_invalid")
        if data["close"] > data["upper"]:
            finding, reasons = "ABOVE_UPPER_BAND", ("close_above_upper_band",)
        elif data["close"] < data["lower"]:
            finding, reasons = "BELOW_LOWER_BAND", ("close_below_lower_band",)
        elif data["close"] > data["middle"]:
            finding, reasons = "UPPER_HALF", ("close_above_middle_band",)
        elif data["close"] < data["middle"]:
            finding, reasons = "LOWER_HALF", ("close_below_middle_band",)
        else:
            finding, reasons = "AT_MIDDLE_BAND", ("close_at_middle_band",)
    elif school_id == "volatility.atr_regime":
        if data["close"] <= 0 or data["atr"] < 0:
            raise SchoolSignalError("atr_price_domain_invalid")
        ratio = data["atr"] / data["close"]
        # Explicit descriptive buckets; these are not calibrated market forecasts.
        if ratio >= Decimal("0.05"):
            finding, reasons = "HIGH_RELATIVE_ATR", ("atr_to_close_at_least_5_percent",)
        elif ratio >= Decimal("0.02"):
            finding, reasons = "MODERATE_RELATIVE_ATR", ("atr_to_close_2_to_5_percent",)
        else:
            finding, reasons = "LOW_RELATIVE_ATR", ("atr_to_close_below_2_percent",)
    elif school_id == "trend.adx_strength":
        if any(data[key] < 0 or data[key] > 100 for key in ("adx", "plus_di", "minus_di")):
            raise SchoolSignalError("adx_value_out_of_range")
        if data["adx"] >= 25 and data["plus_di"] > data["minus_di"]:
            finding, reasons = "STRONG_UPWARD_TREND", ("adx_at_least_25", "plus_di_above_minus_di")
        elif data["adx"] >= 25 and data["minus_di"] > data["plus_di"]:
            finding, reasons = "STRONG_DOWNWARD_TREND", ("adx_at_least_25", "minus_di_above_plus_di")
        elif data["adx"] >= 25:
            finding, reasons = "STRONG_TREND_DIRECTION_UNRESOLVED", ("adx_at_least_25", "direction_tied")
        else:
            finding, reasons = "WEAK_OR_NON_TRENDING", ("adx_below_25",)
    elif school_id == "momentum.stochastic_regime":
        k, d = data["percent_k"], data["percent_d"]
        if not 0 <= k <= 100 or not 0 <= d <= 100:
            raise SchoolSignalError("stochastic_value_out_of_range")
        if k > 80:
            finding, reasons = "OVERBOUGHT_ZONE", ("stochastic_k_above_80",)
        elif k < 20:
            finding, reasons = "OVERSOLD_ZONE", ("stochastic_k_below_20",)
        elif k > d:
            finding, reasons = "POSITIVE_MOMENTUM", ("stochastic_k_above_d",)
        elif k < d:
            finding, reasons = "NEGATIVE_MOMENTUM", ("stochastic_k_below_d",)
        else:
            finding, reasons = "NEUTRAL_MOMENTUM", ("stochastic_k_equals_d",)
    elif school_id == "momentum.cci_regime":
        cci = data["cci"]
        if cci > 100:
            finding, reasons = "POSITIVE_EXTREME", ("cci_above_100",)
        elif cci < -100:
            finding, reasons = "NEGATIVE_EXTREME", ("cci_below_minus_100",)
        elif cci > 0:
            finding, reasons = "POSITIVE_MOMENTUM", ("cci_between_0_and_100",)
        elif cci < 0:
            finding, reasons = "NEGATIVE_MOMENTUM", ("cci_between_minus_100_and_0",)
        else:
            finding, reasons = "NEUTRAL_MOMENTUM", ("cci_at_zero",)
    elif school_id == "momentum.roc_direction":
        roc = data["roc"]
        if roc > 0:
            finding, reasons = "POSITIVE_RATE_OF_CHANGE", ("roc_above_zero",)
        elif roc < 0:
            finding, reasons = "NEGATIVE_RATE_OF_CHANGE", ("roc_below_zero",)
        else:
            finding, reasons = "FLAT_RATE_OF_CHANGE", ("roc_at_zero",)
    elif school_id == "momentum.williams_r_regime":
        value = data["williams_r"]
        if not -100 <= value <= 0:
            raise SchoolSignalError("williams_r_out_of_range")
        if value > -20:
            finding, reasons = "OVERBOUGHT_ZONE", ("williams_r_above_minus_20",)
        elif value < -80:
            finding, reasons = "OVERSOLD_ZONE", ("williams_r_below_minus_80",)
        else:
            finding, reasons = "MID_RANGE", ("williams_r_between_minus_80_and_minus_20",)
    elif school_id == "volatility.keltner_position":
        if not data["lower"] <= data["middle"] <= data["upper"]:
            raise SchoolSignalError("keltner_channel_order_invalid")
        if data["close"] > data["upper"]:
            finding, reasons = "ABOVE_UPPER_CHANNEL", ("close_above_upper_channel",)
        elif data["close"] < data["lower"]:
            finding, reasons = "BELOW_LOWER_CHANNEL", ("close_below_lower_channel",)
        elif data["close"] > data["middle"]:
            finding, reasons = "UPPER_HALF", ("close_above_channel_midline",)
        elif data["close"] < data["middle"]:
            finding, reasons = "LOWER_HALF", ("close_below_channel_midline",)
        else:
            finding, reasons = "AT_MIDLINE", ("close_at_channel_midline",)
    elif school_id == "trend.ichimoku_cloud_position":
        cloud_top, cloud_bottom = max(data["span_a"], data["span_b"]), min(data["span_a"], data["span_b"])
        if data["close"] > cloud_top:
            finding, reasons = "ABOVE_CLOUD", ("close_above_both_spans",)
        elif data["close"] < cloud_bottom:
            finding, reasons = "BELOW_CLOUD", ("close_below_both_spans",)
        else:
            finding, reasons = "INSIDE_CLOUD", ("close_within_cloud_bounds",)
    elif school_id == "trend.ichimoku_conversion_base":
        if data["tenkan"] > data["kijun"]:
            finding, reasons = "CONVERSION_ABOVE_BASE", ("tenkan_above_kijun",)
        elif data["tenkan"] < data["kijun"]:
            finding, reasons = "CONVERSION_BELOW_BASE", ("tenkan_below_kijun",)
        else:
            finding, reasons = "CONVERSION_BASE_EQUAL", ("tenkan_equals_kijun",)
    elif school_id == "momentum.stoch_rsi_regime":
        k, d = data["percent_k"], data["percent_d"]
        if not 0 <= k <= 100 or not 0 <= d <= 100:
            raise SchoolSignalError("stoch_rsi_value_out_of_range")
        if k > 80:
            finding, reasons = "OVERBOUGHT_ZONE", ("stoch_rsi_k_above_80",)
        elif k < 20:
            finding, reasons = "OVERSOLD_ZONE", ("stoch_rsi_k_below_20",)
        elif k > d:
            finding, reasons = "POSITIVE_MOMENTUM", ("stoch_rsi_k_above_d",)
        elif k < d:
            finding, reasons = "NEGATIVE_MOMENTUM", ("stoch_rsi_k_below_d",)
        else:
            finding, reasons = "NEUTRAL_MOMENTUM", ("stoch_rsi_k_equals_d",)
    elif school_id == "volume.mfi_regime":
        mfi = data["mfi"]
        if not 0 <= mfi <= 100:
            raise SchoolSignalError("mfi_value_out_of_range")
        if mfi > 80:
            finding, reasons = "OVERBOUGHT_FLOW_ZONE", ("mfi_above_80",)
        elif mfi < 20:
            finding, reasons = "OVERSOLD_FLOW_ZONE", ("mfi_below_20",)
        elif mfi > 50:
            finding, reasons = "POSITIVE_MONEY_FLOW", ("mfi_above_50",)
        elif mfi < 50:
            finding, reasons = "NEGATIVE_MONEY_FLOW", ("mfi_below_50",)
        else:
            finding, reasons = "NEUTRAL_MONEY_FLOW", ("mfi_at_50",)
    elif school_id == "volume.cmf_flow":
        cmf = data["cmf"]
        if not -1 <= cmf <= 1:
            raise SchoolSignalError("cmf_value_out_of_range")
        if cmf > 0:
            finding, reasons = "POSITIVE_MONEY_FLOW", ("cmf_above_zero",)
        elif cmf < 0:
            finding, reasons = "NEGATIVE_MONEY_FLOW", ("cmf_below_zero",)
        else:
            finding, reasons = "BALANCED_MONEY_FLOW", ("cmf_at_zero",)
    elif school_id == "volume.vwap_position":
        if data["close"] > data["vwap"]:
            finding, reasons = "ABOVE_SESSION_VWAP", ("close_above_session_vwap",)
        elif data["close"] < data["vwap"]:
            finding, reasons = "BELOW_SESSION_VWAP", ("close_below_session_vwap",)
        else:
            finding, reasons = "AT_SESSION_VWAP", ("close_equals_session_vwap",)
    else:
        if data["volume_sma"] <= 0 or data["volume"] < 0:
            raise SchoolSignalError("volume_domain_invalid")
        if data["volume"] > data["volume_sma"]:
            finding, reasons = "ABOVE_AVERAGE_PARTICIPATION", ("volume_above_volume_sma",)
        elif data["volume"] < data["volume_sma"]:
            finding, reasons = "BELOW_AVERAGE_PARTICIPATION", ("volume_below_volume_sma",)
        else:
            finding, reasons = "AT_AVERAGE_PARTICIPATION", ("volume_equals_volume_sma",)

    return SchoolSignal(
        school_id, rule.version, "READY", finding, reasons,
        tuple((key, str(data[key])) for key in rule.required_values),
    )


def evaluate_indicator_school(
    school_id: str,
    indicator_points: tuple[object, ...] | list[object],
    candle: object,
    *,
    input_status: str = "READY",
) -> SchoolSignal:
    """Bind school rules to actual Unit 10 outputs and a canonical Unit 13 candle.

    EMA alignment consumes separately calculated EMA(9) and EMA(21) points.
    Other rules consume the matching latest indicator point. The caller remains
    responsible for passing the evidence-eligibility result from schools.py.
    """
    from radar.analytics.indicators import IndicatorPoint
    from radar.analytics.timeframes import Candle

    rule = _RULES.get(school_id)
    if rule is None:
        raise SchoolSignalError("unknown_school_id")
    if input_status != "READY":
        return evaluate_school_signal(school_id, {}, input_status=input_status)
    if not isinstance(candle, Candle) or candle.state != "CLOSED":
        return evaluate_school_signal(school_id, {}, input_status="UNVERIFIED")
    if not isinstance(indicator_points, (tuple, list)) or not indicator_points:
        raise SchoolSignalError("indicator_points_invalid")
    if any(not isinstance(point, IndicatorPoint) for point in indicator_points):
        raise SchoolSignalError("indicator_point_type_invalid")

    for point in indicator_points:
        if (point.candle_id != candle.candle_id or point.market_id != candle.market_id
                or point.timeframe != candle.timeframe or point.interval_end != candle.end):
            raise SchoolSignalError("indicator_candle_identity_mismatch")
        if point.status != "READY" or not point.values:
            return evaluate_school_signal(school_id, {}, input_status=point.status)

    def select(indicator_id: str, period: int | None = None) -> IndicatorPoint:
        matches = [
            point for point in indicator_points
            if point.indicator_id == indicator_id
            and (period is None or point.parameters.get("period") == period)
        ]
        if len(matches) != 1:
            raise SchoolSignalError(f"indicator_point_selection_invalid:{indicator_id}:{period}")
        return matches[0]

    if school_id == "trend.ema_alignment":
        fast, slow = select("ema", 9), select("ema", 21)
        values = {
            "ema_fast": fast.values["value"],
            "ema_slow": slow.values["value"],
            "close": candle.close,
        }
    elif school_id == "momentum.rsi_regime":
        values = {"rsi": select("rsi").values["value"]}
    elif school_id == "momentum.macd_state":
        values = select("macd").values
    elif school_id == "volatility.bollinger_position":
        values = {**select("bollinger").values, "close": candle.close}
    elif school_id == "volatility.atr_regime":
        values = {"atr": select("atr").values["value"], "close": candle.close}
    elif school_id == "trend.adx_strength":
        values = select("adx").values
    elif school_id == "momentum.stochastic_regime":
        values = select("stochastic").values
    elif school_id == "momentum.cci_regime":
        values = {"cci": select("cci").values["value"]}
    elif school_id == "momentum.roc_direction":
        values = {"roc": select("roc").values["value"]}
    elif school_id == "momentum.williams_r_regime":
        values = {"williams_r": select("williams_r").values["value"]}
    elif school_id == "volatility.keltner_position":
        values = {**select("keltner").values, "close": candle.close}
    elif school_id == "trend.ichimoku_cloud_position":
        values = {**select("ichimoku").values, "close": candle.close}
    elif school_id == "trend.ichimoku_conversion_base":
        values = select("ichimoku").values
    elif school_id == "momentum.stoch_rsi_regime":
        values = select("stoch_rsi").values
    elif school_id == "volume.mfi_regime":
        values = {"mfi": select("mfi").values["value"]}
    elif school_id == "volume.cmf_flow":
        values = {"cmf": select("cmf").values["value"]}
    elif school_id == "volume.vwap_position":
        values = {"vwap": select("vwap").values["value"], "close": candle.close}
    else:
        values = {
            "volume": select("volume_sma").values.get("current_volume", D(0)),
            "volume_sma": select("volume_sma").values["value"],
        }
    return evaluate_school_signal(school_id, values, input_status=input_status)
