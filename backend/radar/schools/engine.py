"""Deterministic, read-only Unit 11 school evaluator over Unit 10 points.

This is a small foundational catalogue, not the required 50-school product
catalogue and not a predictive model. It consumes only existing validated
IndicatorPoint-like records and never fetches or fabricates market data.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Iterable


class SchoolInputError(ValueError):
    """Raised when school definitions or evidence violate the read contract."""


@dataclass(frozen=True, slots=True)
class SchoolDefinition:
    school_id: str
    name: str
    family: str
    version: str
    required_indicators: tuple[str, ...]
    evaluator_id: str
    limitations: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class SchoolEvaluation:
    school_id: str
    school_version: str
    evaluator_id: str
    market_id: str | None
    timeframe: str | None
    candle_id: str | None
    evaluated_at: datetime
    status: str
    interpretation: str | None
    findings: tuple[dict[str, Any], ...]
    evidence_ids: tuple[str, ...]
    missing_inputs: tuple[str, ...]
    confidence_state: str
    limitations: tuple[str, ...]
    freshness: str = "UNASSESSED"
    production_eligible: bool = False
    source_ids: tuple[str, ...] = ()
    formula_ids: tuple[str, ...] = ()
    input_count: int = 0
    data_states: tuple[str, ...] = ()
    capability_statuses: tuple[str, ...] = ()
    origin_states: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, Any]:
        return {
            "school_id": self.school_id,
            "school_version": self.school_version,
            "evaluator_id": self.evaluator_id,
            "market_id": self.market_id,
            "timeframe": self.timeframe,
            "candle_id": self.candle_id,
            "evaluated_at": self.evaluated_at.isoformat(),
            "status": self.status,
            "interpretation": self.interpretation,
            "findings": list(self.findings),
            "evidence_ids": list(self.evidence_ids),
            "missing_inputs": list(self.missing_inputs),
            "confidence_state": self.confidence_state,
            "limitations": list(self.limitations),
            "freshness": self.freshness,
            "production_eligible": self.production_eligible,
            "source_ids": list(self.source_ids),
            "formula_ids": list(self.formula_ids),
            "input_count": self.input_count,
            "data_states": list(self.data_states),
            "capability_statuses": list(self.capability_statuses),
            "origin_states": list(self.origin_states),
        }


_COMMON_LIMITATIONS = (
    "research_only_not_a_trade_instruction",
    "not_a_calibrated_probability_or_prediction",
    "closed_candle_indicator_evidence_only",
    "does_not_establish_live_source_availability",
    "school_thresholds_are_research_defaults_owner_approval_required",
    "freshness_not_assessed_by_this_evaluator",
)

SCHOOL_CATALOGUE: tuple[SchoolDefinition, ...] = (
    SchoolDefinition(
        "prototype.trend.sma_alignment", "Simple moving-average alignment", "trend", "1.0.0",
        ("sma",), "school.sma_alignment.v1",
        _COMMON_LIMITATIONS + ("requires_sma_period_20_and_50",),
    ),
    SchoolDefinition(
        "prototype.momentum.rsi_zone", "Relative-strength index zone", "momentum", "1.0.0",
        ("rsi",), "school.rsi_zone.v1",
        _COMMON_LIMITATIONS + ("zone_labels_are_descriptive_not_entry_signals",),
    ),
    SchoolDefinition(
        "prototype.momentum.roc_direction", "Rate-of-change direction", "momentum", "1.0.0",
        ("roc",), "school.roc_direction.v1",
        _COMMON_LIMITATIONS + ("flat_tolerance_is_exact_zero",),
    ),
    SchoolDefinition(
        "prototype.momentum.macd_state", "MACD line and signal state", "momentum", "1.0.0",
        ("macd",), "school.macd_state.v1",
        _COMMON_LIMITATIONS + ("histogram_sign_is_not_a_calibrated_signal",),
    ),
    SchoolDefinition(
        "prototype.trend.adx_strength", "Average directional index strength", "trend", "1.0.0",
        ("adx",), "school.adx_strength.v1",
        _COMMON_LIMITATIONS + ("strength_is_not_direction",),
    ),
    SchoolDefinition(
        "prototype.trend.ema_alignment", "Exponential moving-average alignment", "trend", "1.0.0",
        ("ema",), "school.ema_alignment.v1",
        _COMMON_LIMITATIONS + ("requires_ema_period_20_and_50",),
    ),
    SchoolDefinition(
        "prototype.momentum.stochastic_zone", "Stochastic oscillator zone and line relation", "momentum", "1.0.0",
        ("stochastic",), "school.stochastic_zone.v1",
        _COMMON_LIMITATIONS + ("80_20_zones_are_research_defaults",),
    ),
    SchoolDefinition(
        "prototype.momentum.williams_r_zone", "Williams percent R zone", "momentum", "1.0.0",
        ("williams_r",), "school.williams_r_zone.v1",
        _COMMON_LIMITATIONS + ("minus_20_minus_80_zones_are_research_defaults",),
    ),
    SchoolDefinition(
        "prototype.momentum.cci_zone", "Commodity channel index zone", "momentum", "1.0.0",
        ("cci",), "school.cci_zone.v1",
        _COMMON_LIMITATIONS + ("plus_minus_100_zones_are_research_defaults",),
    ),
    SchoolDefinition(
        "prototype.volume.mfi_zone", "Money flow index zone", "volume", "1.0.0",
        ("mfi",), "school.mfi_zone.v1",
        _COMMON_LIMITATIONS + ("80_20_zones_require_verified_volume_semantics",),
    ),
    SchoolDefinition(
        "prototype.volume.cmf_flow", "Chaikin money-flow direction", "volume", "1.0.0",
        ("cmf",), "school.cmf_flow.v1",
        _COMMON_LIMITATIONS + ("volume_semantics_must_be_verified_upstream",),
    ),
    SchoolDefinition(
        "prototype.trend.dema_alignment", "Double exponential moving-average alignment", "trend", "1.0.0",
        ("dema",), "school.dema_alignment.v1",
        _COMMON_LIMITATIONS + ("requires_dema_period_20_and_50",),
    ),
    SchoolDefinition(
        "prototype.trend.tema_alignment", "Triple exponential moving-average alignment", "trend", "1.0.0",
        ("tema",), "school.tema_alignment.v1",
        _COMMON_LIMITATIONS + ("requires_tema_period_20_and_50",),
    ),
    SchoolDefinition(
        "prototype.trend.wma_alignment", "Weighted moving-average alignment", "trend", "1.0.0",
        ("wma",), "school.wma_alignment.v1",
        _COMMON_LIMITATIONS + ("requires_wma_period_20_and_50",),
    ),
    SchoolDefinition(
        "prototype.momentum.stoch_rsi_state", "Stochastic RSI zone and line relation", "momentum", "1.0.0",
        ("stoch_rsi",), "school.stoch_rsi_state.v1",
        _COMMON_LIMITATIONS + ("80_20_zones_are_research_defaults",),
    ),
    SchoolDefinition(
        "prototype.trend.ichimoku_structure", "Ichimoku conversion-base and cloud structure", "trend", "1.0.0",
        ("ichimoku",), "school.ichimoku_structure.v1",
        _COMMON_LIMITATIONS + ("cloud_is_forward_projected_not_current_price_position",),
    ),
)


def _utc(value: Any) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise SchoolInputError("evaluation_time_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


def _point_key(point: Any) -> tuple[str, str, str]:
    return (str(point.market_id), str(point.timeframe), str(point.candle_id))


def _select(
    points: Iterable[Any], indicator_id: str, *, as_of: datetime,
    market_id: str | None, timeframe: str | None, candle_id: str | None,
    period: int | None = None,
    required_parameters: dict[str, Any] | None = None,
) -> Any | None:
    candidates = []
    for point in points:
        if getattr(point, "indicator_id", None) != indicator_id:
            continue
        if market_id is not None and point.market_id != market_id:
            continue
        if timeframe is not None and point.timeframe != timeframe:
            continue
        if candle_id is not None and point.candle_id != candle_id:
            continue
        if getattr(point, "status", None) != "READY":
            continue
        if getattr(point, "formula_version", None) != "1":
            continue
        if getattr(point, "formula_id", None) != f"radar.indicator.{indicator_id}":
            continue
        # Unit 10's canonical output is a closed candle. Check the full
        # availability boundary, not only the calculation timestamp.
        timestamps = (
            getattr(point, "evaluated_at", None),
            getattr(point, "source_ts", None),
            getattr(point, "received_at", None),
            getattr(point, "interval_end", None),
        )
        try:
            if any(_utc(value) > as_of for value in timestamps):
                continue
        except SchoolInputError:
            continue
        provenance = getattr(point, "input_provenance", None)
        if not provenance or not getattr(point, "input_candle_ids", None):
            continue
        temporal_ok = True
        for item in provenance:
            try:
                if (item.get("state") != "CLOSED"
                        or item.get("market_id") != point.market_id
                        or not item.get("source_id")
                        or item.get("data_state") not in {
                            "LIVE", "DELAYED", "PARTIAL", "MOCK",
                            "TEST_FIXTURE", "ADAPTER_REQUIRED", "UNAVAILABLE"
                        }
                        or item.get("capability_status") not in {
                            "SUPPORTED", "PARTIAL", "UNSUPPORTED", "UNTESTED",
                            "GEO_BLOCKED", "ERROR"
                        }
                        or any(_utc(item.get(key)) > as_of for key in
                               ("source_ts", "received_at", "evaluated_at", "interval_end"))):
                    temporal_ok = False
                    break
            except (AttributeError, SchoolInputError):
                temporal_ok = False
                break
        if not temporal_ok:
            continue
        params = getattr(point, "parameters", {}) or {}
        if period is not None and params.get("period") != period:
            continue
        if required_parameters is not None and any(params.get(key) != value for key, value in required_parameters.items()):
            continue
        candidates.append(point)
    if len(candidates) > 1:
        raise SchoolInputError(f"ambiguous_{indicator_id}_evidence")
    return candidates[0] if candidates else None


def _result(
    definition: SchoolDefinition, *, as_of: datetime, points: list[Any],
    interpretation: str | None, findings: tuple[dict[str, Any], ...],
    required: tuple[str, ...], missing: tuple[str, ...] = (),
) -> SchoolEvaluation:
    evidence_ids = tuple(dict.fromkeys(
        str(item)
        for point in points
        for item in getattr(point, "input_candle_ids", ())
        if item
    ))
    identity = _point_key(points[0]) if points else (None, None, None)
    status = "READY" if points and not missing else "INSUFFICIENT_HISTORY"
    return SchoolEvaluation(
        school_id=definition.school_id,
        school_version=definition.version,
        evaluator_id=definition.evaluator_id,
        market_id=identity[0],
        timeframe=identity[1],
        candle_id=identity[2],
        evaluated_at=as_of,
        status=status,
        interpretation=interpretation if status == "READY" else None,
        findings=findings,
        evidence_ids=evidence_ids,
        missing_inputs=missing,
        confidence_state="EVIDENCE_PRESENT_UNCALIBRATED" if status == "READY" else "INSUFFICIENT_EVIDENCE",
        limitations=definition.limitations,
        freshness="UNASSESSED",
        production_eligible=False,
        source_ids=tuple(dict.fromkeys(str(getattr(point, "source_id", "")) for point in points if getattr(point, "source_id", None))),
        formula_ids=tuple(dict.fromkeys(str(getattr(point, "formula_id", "")) for point in points if getattr(point, "formula_id", None))),
        input_count=sum(int(getattr(point, "input_count", 0)) for point in points),
        data_states=tuple(dict.fromkeys(
            str(item.get("data_state")) for point in points
            for item in getattr(point, "input_provenance", ()) if item.get("data_state")
        )),
        capability_statuses=tuple(dict.fromkeys(
            str(item.get("capability_status")) for point in points
            for item in getattr(point, "input_provenance", ()) if item.get("capability_status")
        )),
        origin_states=tuple(dict.fromkeys(
            str(item.get("origin")) for point in points
            for item in getattr(point, "input_provenance", ()) if item.get("origin")
        )),
    )


def evaluate_school(
    school_id: str, indicator_points: Iterable[Any], *, as_of: datetime,
    market_id: str | None = None, timeframe: str | None = None,
    candle_id: str | None = None,
) -> SchoolEvaluation:
    """Evaluate one school against a single candle identity and a strict as-of cut."""
    instant = _utc(as_of)
    definitions = {item.school_id: item for item in SCHOOL_CATALOGUE}
    if school_id not in definitions:
        raise SchoolInputError("school_not_registered")
    definition = definitions[school_id]
    points = list(indicator_points)

    alignment_indicators = {
        "prototype.trend.sma_alignment": "sma", "prototype.trend.ema_alignment": "ema",
        "prototype.trend.dema_alignment": "dema", "prototype.trend.tema_alignment": "tema",
        "prototype.trend.wma_alignment": "wma",
    }
    if school_id in alignment_indicators:
        indicator_id = alignment_indicators[school_id]
        prefix = indicator_id
        fast = _select(points, indicator_id, as_of=instant, market_id=market_id,
                       timeframe=timeframe, candle_id=candle_id, period=20)
        slow = _select(points, indicator_id, as_of=instant, market_id=market_id,
                       timeframe=timeframe, candle_id=candle_id, period=50)
        if fast is None or slow is None:
            missing = tuple(name for name, point in ((f"{prefix}:20", fast), (f"{prefix}:50", slow)) if point is None)
            return _result(definition, as_of=instant, points=[p for p in (fast, slow) if p],
                           interpretation=None, findings=(), required=(f"{prefix}:20", f"{prefix}:50"), missing=missing)
        if _point_key(fast) != _point_key(slow):
            raise SchoolInputError("mixed_candle_identity")
        a, b = fast.values.get("value"), slow.values.get("value")
        if not isinstance(a, Decimal) or not isinstance(b, Decimal) or not a.is_finite() or not b.is_finite():
            raise SchoolInputError(f"{prefix}_value_invalid")
        interpretation = "FAST_ABOVE_SLOW" if a > b else "FAST_BELOW_SLOW" if a < b else "ALIGNED"
        return _result(definition, as_of=instant, points=[fast, slow], interpretation=interpretation,
                       findings=({"rule":f"{prefix}20_vs_{prefix}50","observed_fast":str(a),"observed_slow":str(b),
                                  "result":interpretation},), required=(f"{prefix}:20",f"{prefix}:50"))

    indicator = definition.required_indicators[0]
    expected_params = {
        "prototype.momentum.rsi_zone": {"period": 14},
        "prototype.momentum.roc_direction": {"period": 12},
        "prototype.momentum.macd_state": {"fast": 12, "slow": 26, "signal": 9},
        "prototype.trend.adx_strength": {"period": 14},
        "prototype.momentum.stochastic_zone": {"period": 14, "smooth_k": 3, "smooth_d": 3},
        "prototype.momentum.williams_r_zone": {"period": 14},
        "prototype.momentum.cci_zone": {"period": 20},
        "prototype.volume.mfi_zone": {"period": 14},
        "prototype.volume.cmf_flow": {"period": 20},
        "prototype.momentum.stoch_rsi_state": {"rsi_period": 14, "period": 14, "smooth_k": 3, "smooth_d": 3},
        "prototype.trend.ichimoku_structure": {"conversion": 9, "base": 26, "span_b": 52},
    }
    point = _select(points, indicator, as_of=instant, market_id=market_id,
                    timeframe=timeframe, candle_id=candle_id,
                    required_parameters=expected_params.get(school_id))
    if point is None:
        return _result(definition, as_of=instant, points=[], interpretation=None,
                       findings=(), required=(indicator,), missing=(indicator,))
    values = point.values
    if school_id == "prototype.momentum.rsi_zone":
        value = values.get("value")
        if not isinstance(value, Decimal) or not value.is_finite() or value < 0 or value > 100:
            raise SchoolInputError("rsi_value_invalid")
        interpretation = "OVERBOUGHT_ZONE" if value >= 70 else "OVERSOLD_ZONE" if value <= 30 else "MID_RANGE"
        findings = ({"rule":"rsi_0_100_zone","observed":str(value),"result":interpretation},)
    elif school_id == "prototype.momentum.roc_direction":
        value = values.get("value")
        if not isinstance(value, Decimal) or not value.is_finite():
            raise SchoolInputError("roc_value_invalid")
        interpretation = "POSITIVE" if value > 0 else "NEGATIVE" if value < 0 else "FLAT"
        findings = ({"rule":"roc_sign","observed":str(value),"result":interpretation},)
    elif school_id == "prototype.momentum.macd_state":
        macd, signal, histogram = (values.get(key) for key in ("macd","signal","histogram"))
        if any(not isinstance(v, Decimal) or not v.is_finite() for v in (macd,signal,histogram)):
            raise SchoolInputError("macd_values_invalid")
        interpretation = "BULLISH_CONFIGURATION" if macd > signal and histogram > 0 else (
            "BEARISH_CONFIGURATION" if macd < signal and histogram < 0 else "MIXED_CONFIGURATION"
        )
        findings = ({"rule":"macd_vs_signal","observed_macd":str(macd),
                     "observed_signal":str(signal),"observed_histogram":str(histogram),
                     "result":interpretation},)
    elif school_id == "prototype.trend.adx_strength":
        value = values.get("adx")
        if not isinstance(value, Decimal) or not value.is_finite() or value < 0 or value > 100:
            raise SchoolInputError("adx_value_invalid")
        interpretation = "TREND_STRENGTH_THRESHOLD_MET" if value >= 25 else "TREND_STRENGTH_THRESHOLD_NOT_MET"
        findings = ({"rule":"adx_25_strength_threshold","observed":str(value),"threshold":"25",
                     "result":interpretation},)
    elif school_id == "prototype.momentum.stochastic_zone":
        k, d = values.get("percent_k"), values.get("percent_d")
        if any(not isinstance(v, Decimal) or not v.is_finite() or v < 0 or v > 100 for v in (k, d)):
            raise SchoolInputError("stochastic_values_invalid")
        zone = "OVERBOUGHT_ZONE" if k >= 80 else "OVERSOLD_ZONE" if k <= 20 else "MID_RANGE"
        relation = "K_ABOVE_D" if k > d else "K_BELOW_D" if k < d else "K_EQUALS_D"
        interpretation = f"{zone}:{relation}"
        findings = ({"rule":"stochastic_80_20_zone_and_k_d_relation","percent_k":str(k),
                     "percent_d":str(d),"result":interpretation},)
    elif school_id == "prototype.momentum.williams_r_zone":
        value = values.get("value")
        if not isinstance(value, Decimal) or not value.is_finite() or value < -100 or value > 0:
            raise SchoolInputError("williams_r_value_invalid")
        interpretation = "OVERBOUGHT_ZONE" if value >= -20 else "OVERSOLD_ZONE" if value <= -80 else "MID_RANGE"
        findings = ({"rule":"williams_r_minus20_minus80_zone","observed":str(value),"result":interpretation},)
    elif school_id == "prototype.momentum.cci_zone":
        value = values.get("value")
        if not isinstance(value, Decimal) or not value.is_finite():
            raise SchoolInputError("cci_value_invalid")
        interpretation = "POSITIVE_EXTREME" if value >= 100 else "NEGATIVE_EXTREME" if value <= -100 else "CENTRAL_RANGE"
        findings = ({"rule":"cci_plus_minus100_zone","observed":str(value),"result":interpretation},)
    elif school_id == "prototype.volume.mfi_zone":
        value = values.get("value")
        if not isinstance(value, Decimal) or not value.is_finite() or value < 0 or value > 100:
            raise SchoolInputError("mfi_value_invalid")
        interpretation = "OVERBOUGHT_ZONE" if value >= 80 else "OVERSOLD_ZONE" if value <= 20 else "MID_RANGE"
        findings = ({"rule":"mfi_80_20_zone","observed":str(value),"result":interpretation},)
    elif school_id == "prototype.volume.cmf_flow":
        value = values.get("value")
        if not isinstance(value, Decimal) or not value.is_finite() or value < -1 or value > 1:
            raise SchoolInputError("cmf_value_invalid")
        interpretation = "POSITIVE_FLOW" if value > 0 else "NEGATIVE_FLOW" if value < 0 else "NEUTRAL_FLOW"
        findings = ({"rule":"cmf_sign","observed":str(value),"result":interpretation},)
    elif school_id == "prototype.momentum.stoch_rsi_state":
        k, d = values.get("percent_k"), values.get("percent_d")
        if any(not isinstance(v, Decimal) or not v.is_finite() or v < 0 or v > 100 for v in (k, d)):
            raise SchoolInputError("stoch_rsi_values_invalid")
        zone = "OVERBOUGHT_ZONE" if k >= 80 else "OVERSOLD_ZONE" if k <= 20 else "MID_RANGE"
        relation = "K_ABOVE_D" if k > d else "K_BELOW_D" if k < d else "K_EQUALS_D"
        interpretation = f"{zone}:{relation}"
        findings = ({"rule":"stoch_rsi_80_20_zone_and_k_d_relation","percent_k":str(k),
                     "percent_d":str(d),"result":interpretation},)
    elif school_id == "prototype.trend.ichimoku_structure":
        tenkan, kijun, span_a, span_b = (values.get(key) for key in ("tenkan","kijun","span_a","span_b"))
        if any(not isinstance(v, Decimal) or not v.is_finite() for v in (tenkan,kijun,span_a,span_b)):
            raise SchoolInputError("ichimoku_values_invalid")
        line_state = "TENKAN_ABOVE_KIJUN" if tenkan > kijun else "TENKAN_BELOW_KIJUN" if tenkan < kijun else "TENKAN_EQUALS_KIJUN"
        cloud_state = "BULLISH_CLOUD" if span_a > span_b else "BEARISH_CLOUD" if span_a < span_b else "FLAT_CLOUD"
        interpretation = f"{line_state}:{cloud_state}"
        findings = ({"rule":"ichimoku_conversion_base_and_projected_cloud","tenkan":str(tenkan),
                     "kijun":str(kijun),"span_a":str(span_a),"span_b":str(span_b),
                     "result":interpretation},)
    else:
        raise SchoolInputError("school_evaluator_missing")
    return _result(definition, as_of=instant, points=[point], interpretation=interpretation,
                   findings=findings, required=definition.required_indicators)


def evaluate_school_catalogue(
    indicator_points: Iterable[Any], *, as_of: datetime,
    market_id: str | None = None, timeframe: str | None = None,
    candle_id: str | None = None,
) -> tuple[SchoolEvaluation, ...]:
    """Evaluate all currently registered foundational schools; no consensus is forced."""
    points = list(indicator_points)
    return tuple(
        evaluate_school(item.school_id, points, as_of=as_of, market_id=market_id,
                        timeframe=timeframe, candle_id=candle_id)
        for item in SCHOOL_CATALOGUE
    )
