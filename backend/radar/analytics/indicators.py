"""Deterministic, read-only technical indicators over canonical closed candles.

All calculations are provider-neutral. Inputs must already carry valid candle identity,
UTC boundaries, source lineage and volume semantics. No database or network I/O occurs.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import timezone
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from typing import Any

from radar.analytics.timeframes import Candle, CandleValidationError

D = Decimal
FORMULA_VERSION = "1"
COMPUTE_PRECISION = 60
OUTPUT_PRECISION = 28


class IndicatorInputError(ValueError):
    """Raised when indicator inputs or parameters are incompatible."""


DEFAULT_PARAMETERS: dict[str, dict[str, Any]] = {
    "sma": {"period": 20},
    "dema": {"period": 20},
    "tema": {"period": 20},
    "wma": {"period": 20},
    "donchian": {"period": 20},
    "ema": {"period": 20},
    "macd": {"fast": 12, "slow": 26, "signal": 9},
    "ppo": {"fast": 12, "slow": 26, "signal": 9},
    "trix": {"period": 15},
    "dpo": {"period": 20},
    "awesome_oscillator": {"fast": 5, "slow": 34},
    "fisher": {"period": 10},
    "kst": {"roc1": 10, "roc2": 15, "roc3": 20, "roc4": 30,
            "sma1": 10, "sma2": 10, "sma3": 10, "sma4": 15, "signal": 9},
    "ultimate_oscillator": {"short": 7, "medium": 14, "long": 28},
    "force_index": {"period": 13},
    "adx": {"period": 14},
    "ichimoku": {"conversion": 9, "base": 26, "span_b": 52},
    "rsi": {"period": 14},
    "stochastic": {"period": 14, "smooth_k": 3, "smooth_d": 3},
    "stoch_rsi": {"rsi_period": 14, "period": 14, "smooth_k": 3, "smooth_d": 3},
    "cci": {"period": 20},
    "williams_r": {"period": 14},
    "roc": {"period": 12},
    "bollinger": {"period": 20, "multiplier": D("2")},
    "atr": {"period": 14},
    "atr_expansion": {"period": 14},
    "range_expansion": {"period": 14},
    "keltner": {"ema_period": 20, "atr_period": 14, "multiplier": D("2")},
    "obv": {},
    "obv_slope": {"period": 14},
    "ad_slope": {"period": 14},
    "volume_oscillator": {"fast": 5, "slow": 20, "signal": 5},
    "vwap": {},
    "mfi": {"period": 14},
    "cmf": {"period": 20},
    "volume_sma": {"period": 20},
    "aroon": {"period": 25},
    "vortex": {"period": 14},
    "linear_regression": {"period": 14},
}
PERIOD_KEYS = {
    "period", "fast", "slow", "signal", "smooth_k", "smooth_d",
    "rsi_period", "ema_period", "atr_period", "conversion", "base", "span_b", "short", "medium", "long",
    "roc1", "roc2", "roc3", "roc4", "sma1", "sma2", "sma3", "sma4",
}


@dataclass(frozen=True, slots=True)
class IndicatorPoint:
    candle_id: str
    market_id: str
    source_id: str
    timeframe: str
    evaluated_at: Any
    indicator_id: str
    formula_id: str
    formula_version: str
    parameters: dict[str, Any]
    status: str
    values: dict[str, Decimal]
    input_candle_ids: tuple[str, ...]
    market_type: str
    contract_id: str | None
    quote_currency: str | None
    source_ts: Any
    received_at: Any
    interval_start: Any
    interval_end: Any
    input_count: int
    volume_unit: str | None
    volume_semantics: str | None
    missing_interval_state: str
    output_unit: str
    display_shift_periods: int
    value_display_shift_periods: dict[str, int]
    input_provenance: tuple[dict[str, Any], ...]

    def as_dict(self) -> dict[str, Any]:
        return {
            "candle_id": self.candle_id,
            "market_id": self.market_id,
            "source_id": self.source_id,
            "timeframe": self.timeframe,
            "evaluated_at": self.evaluated_at.isoformat(),
            "indicator_id": self.indicator_id,
            "formula_id": self.formula_id,
            "formula_version": self.formula_version,
            "parameters": {
                key: canonical_decimal(value) if isinstance(value, Decimal) else value
                for key, value in self.parameters.items()
            },
            "status": self.status,
            "values": {key: canonical_decimal(value) for key, value in self.values.items()},
            "input_candle_ids": list(self.input_candle_ids),
            "market_type": self.market_type,
            "contract_id": self.contract_id,
            "quote_currency": self.quote_currency,
            "source_ts": self.source_ts.isoformat(),
            "received_at": self.received_at.isoformat(),
            "interval_start": self.interval_start.isoformat(),
            "interval_end": self.interval_end.isoformat(),
            "input_count": self.input_count,
            "volume_unit": self.volume_unit,
            "volume_semantics": self.volume_semantics,
            "missing_interval_state": self.missing_interval_state,
            "output_unit": self.output_unit,
            "display_shift_periods": self.display_shift_periods,
            "value_display_shift_periods": dict(self.value_display_shift_periods),
            "input_provenance": [
                {
                    **item,
                    "source_ts": item["source_ts"].isoformat(),
                    "received_at": item["received_at"].isoformat(),
                    "evaluated_at": item["evaluated_at"].isoformat(),
                    "interval_start": item["interval_start"].isoformat(),
                    "interval_end": item["interval_end"].isoformat(),
                }
                for item in self.input_provenance
            ],
        }


def canonical_decimal(value: Decimal) -> str:
    if value == 0:
        return "0"
    text = format(value.normalize(), "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def _round_output(value: Decimal) -> Decimal:
    with localcontext() as ctx:
        ctx.prec = OUTPUT_PRECISION
        ctx.rounding = ROUND_HALF_EVEN
        return +value


def _parameters(indicator_id: str, supplied: dict[str, Any] | None) -> dict[str, Any]:
    if indicator_id not in DEFAULT_PARAMETERS:
        raise IndicatorInputError("indicator_not_registered")
    params = dict(DEFAULT_PARAMETERS[indicator_id])
    supplied = supplied or {}
    unknown = set(supplied) - set(params)
    if unknown:
        raise IndicatorInputError("unknown_indicator_parameter")
    params.update(supplied)
    for key in PERIOD_KEYS.intersection(params):
        value = params[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise IndicatorInputError(f"{key}_must_be_integer")
        low, high = (1, 100) if key in {"smooth_k", "smooth_d"} else (2, 1000)
        if not low <= value <= high:
            raise IndicatorInputError(f"{key}_out_of_bounds")
    if indicator_id in {"macd", "ppo", "volume_oscillator", "awesome_oscillator"} and params["fast"] >= params["slow"]:
        raise IndicatorInputError(f"{indicator_id}_fast_must_be_less_than_slow")
    if indicator_id == "kst" and not (params["roc1"] < params["roc2"] < params["roc3"] < params["roc4"]):
        raise IndicatorInputError("kst_roc_period_order_invalid")
    if indicator_id == "ultimate_oscillator" and not (
        params["short"] < params["medium"] < params["long"]
    ):
        raise IndicatorInputError("ultimate_oscillator_period_order_invalid")
    if indicator_id == "ichimoku" and not (
        params["conversion"] < params["base"] < params["span_b"]
    ):
        raise IndicatorInputError("ichimoku_period_order_invalid")
    for key in {"multiplier"}.intersection(params):
        value = D(str(params[key]))
        if not value.is_finite() or value <= 0 or value > 10:
            raise IndicatorInputError("multiplier_out_of_bounds")
        params[key] = value
    return params


def _sma(values: list[Decimal | None], period: int) -> list[Decimal | None]:
    out: list[Decimal | None] = [None] * len(values)
    for i in range(period - 1, len(values)):
        window = values[i - period + 1:i + 1]
        if all(value is not None for value in window):
            out[i] = sum(window, D(0)) / D(period)
    return out


def _ema(values: list[Decimal | None], period: int) -> list[Decimal | None]:
    out: list[Decimal | None] = [None] * len(values)
    seed: list[Decimal] = []
    previous: Decimal | None = None
    alpha = D(2) / D(period + 1)
    for i, value in enumerate(values):
        if value is None:
            seed = []
            previous = None
            continue
        if previous is None:
            seed.append(value)
            if len(seed) == period:
                previous = sum(seed, D(0)) / D(period)
                out[i] = previous
                seed = []
        else:
            previous = alpha * value + (D(1) - alpha) * previous
            out[i] = previous
    return out


def _wilder(values: list[Decimal | None], period: int) -> list[Decimal | None]:
    out: list[Decimal | None] = [None] * len(values)
    seed: list[Decimal] = []
    previous: Decimal | None = None
    for i, value in enumerate(values):
        if value is None:
            seed = []
            previous = None
            continue
        if previous is None:
            seed.append(value)
            if len(seed) == period:
                previous = sum(seed, D(0)) / D(period)
                out[i] = previous
                seed = []
        else:
            previous = (previous * D(period - 1) + value) / D(period)
            out[i] = previous
    return out


def _rolling_extreme(values: list[Decimal], period: int, *, high: bool) -> list[Decimal | None]:
    out: list[Decimal | None] = [None] * len(values)
    for i in range(period - 1, len(values)):
        window = values[i - period + 1:i + 1]
        out[i] = max(window) if high else min(window)
    return out


def _typical(candle: Candle) -> Decimal:
    return (candle.high + candle.low + candle.close) / D(3)


def _true_ranges(candles: list[Candle]) -> list[Decimal]:
    out: list[Decimal] = []
    for i, candle in enumerate(candles):
        if i == 0:
            out.append(candle.high - candle.low)
        else:
            previous_close = candles[i - 1].close
            out.append(max(
                candle.high - candle.low,
                abs(candle.high - previous_close),
                abs(candle.low - previous_close),
            ))
    return out


def _volume_window_ok(candles: list[Candle]) -> bool:
    if not candles:
        return False
    first = candles[0]
    if first.volume is None or first.volume_unit is None or first.volume_semantics is None:
        return False
    return all(
        candle.volume is not None
        and candle.volume_unit == first.volume_unit
        and candle.volume_semantics == first.volume_semantics
        for candle in candles
    )


def _calculate_segment(
    indicator_id: str, candles: list[Candle], params: dict[str, Any]
) -> tuple[list[dict[str, Decimal] | None], list[str | None]]:
    count = len(candles)
    rows: list[dict[str, Decimal] | None] = [None] * count
    reasons: list[str | None] = [None] * count
    closes = [c.close for c in candles]
    highs = [c.high for c in candles]
    lows = [c.low for c in candles]

    if indicator_id in {"sma", "ema"}:
        period = params["period"]
        series = _sma(closes, period) if indicator_id == "sma" else _ema(closes, period)
        for i, value in enumerate(series):
            if value is not None:
                rows[i] = {"value": value}

    elif indicator_id in {"dema", "tema"}:
        period = params["period"]
        ema1 = _ema(closes, period)
        ema2 = _ema(ema1, period)
        ema3 = _ema(ema2, period) if indicator_id == "tema" else None
        for i, (first, second) in enumerate(zip(ema1, ema2)):
            if first is None or second is None:
                continue
            if indicator_id == "dema":
                rows[i] = {"value": D(2) * first - second}
            elif ema3 is not None and ema3[i] is not None:
                rows[i] = {"value": D(3) * first - D(3) * second + ema3[i]}

    elif indicator_id == "wma":
        period = params["period"]
        denominator = D(period * (period + 1) // 2)
        for index in range(period - 1, count):
            window = closes[index - period + 1:index + 1]
            value = sum((item * D(weight) for weight, item in enumerate(window, 1)), D(0)) / denominator
            rows[index] = {"value": value}

    elif indicator_id == "donchian":
        period = params["period"]
        # Compare the current close with the preceding completed channel.
        for i in range(period, count):
            window_highs = highs[i - period:i]
            window_lows = lows[i - period:i]
            upper, lower = max(window_highs), min(window_lows)
            rows[i] = {"upper": upper, "middle": (upper + lower) / D(2), "lower": lower}

    elif indicator_id == "macd":
        fast = _ema(closes, params["fast"])
        slow = _ema(closes, params["slow"])
        macd = [None if a is None or b is None else a - b for a, b in zip(fast, slow)]
        signal = _ema(macd, params["signal"])
        for i, value in enumerate(macd):
            if value is not None and signal[i] is not None:
                rows[i] = {"macd": value, "signal": signal[i], "histogram": value - signal[i]}

    elif indicator_id == "ppo":
        fast = _ema(closes, params["fast"])
        slow = _ema(closes, params["slow"])
        ppo: list[Decimal | None] = [None] * count
        for i, (fast_value, slow_value) in enumerate(zip(fast, slow)):
            if fast_value is None or slow_value is None:
                continue
            if slow_value == 0:
                reasons[i] = "NO_VARIATION"
                continue
            ppo[i] = D(100) * (fast_value - slow_value) / slow_value
        signal = _ema(ppo, params["signal"])
        for i, value in enumerate(ppo):
            if value is not None and signal[i] is not None:
                rows[i] = {"ppo": value, "signal": signal[i]}

    elif indicator_id == "awesome_oscillator":
        median = [(c.high + c.low) / D(2) for c in candles]
        fast = _sma(median, params["fast"])
        slow = _sma(median, params["slow"])
        for i, (fast_value, slow_value) in enumerate(zip(fast, slow)):
            if fast_value is not None and slow_value is not None:
                rows[i] = {"value": fast_value - slow_value}

    elif indicator_id == "dpo":
        period = params["period"]
        displacement = period // 2 + 1
        average = _sma(closes, period)
        for i in range(period - 1 + displacement, count):
            if average[i] is not None:
                rows[i] = {"value": closes[i - displacement] - average[i]}

    elif indicator_id == "fisher":
        period = params["period"]
        median = [(c.high + c.low) / D(2) for c in candles]
        smoothed: Decimal | None = None
        previous_fisher: Decimal | None = None
        for i in range(period - 1, count):
            window = median[i - period + 1:i + 1]
            highest, lowest = max(window), min(window)
            if highest == lowest:
                reasons[i] = "NO_VARIATION"
                smoothed = None
                previous_fisher = None
                continue
            normalized = D(2) * ((median[i] - lowest) / (highest - lowest) - D("0.5"))
            smoothed = D("0.33") * normalized + D("0.67") * (smoothed or D(0))
            smoothed = min(D("0.999"), max(D("-0.999"), smoothed))
            current_fisher = (
                D("0.5") * ((D(1) + smoothed) / (D(1) - smoothed)).ln()
                + D("0.5") * (previous_fisher or D(0))
            )
            if previous_fisher is not None:
                rows[i] = {"fisher": current_fisher, "trigger": previous_fisher}
            previous_fisher = current_fisher

    elif indicator_id == "force_index":
        period = params["period"]
        force_values: list[Decimal | None] = [None] * count
        expected_volume_unit = expected_volume_semantics = None
        for i, candle in enumerate(candles):
            if not _volume_window_ok([candle]):
                reasons[i] = "UNVERIFIED"
                continue
            if expected_volume_unit is None:
                expected_volume_unit = candle.volume_unit
                expected_volume_semantics = candle.volume_semantics
            if (candle.volume_unit, candle.volume_semantics) != (
                expected_volume_unit, expected_volume_semantics
            ):
                reasons[i] = "UNVERIFIED"
                continue
            if i > 0:
                force_values[i] = (closes[i] - closes[i - 1]) * candle.volume
        smoothed_force = _ema(force_values, period)
        for i, value in enumerate(smoothed_force):
            if value is not None:
                rows[i] = {"force": value}

    elif indicator_id == "ultimate_oscillator":
        short_period, medium_period, long_period = (
            params["short"], params["medium"], params["long"]
        )
        buying_pressure: list[Decimal] = []
        true_range: list[Decimal] = []
        for i, candle in enumerate(candles):
            previous_close = closes[i - 1] if i else closes[i]
            true_low = min(candle.low, previous_close)
            true_high = max(candle.high, previous_close)
            buying_pressure.append(candle.close - true_low)
            true_range.append(true_high - true_low)

        def rolling_ratio(period: int, index: int) -> Decimal | None:
            start = index - period + 1
            bp_sum = sum(buying_pressure[start:index + 1], D(0))
            tr_sum = sum(true_range[start:index + 1], D(0))
            if tr_sum == 0:
                return None
            return bp_sum / tr_sum

        for i in range(long_period - 1, count):
            short_avg = rolling_ratio(short_period, i)
            medium_avg = rolling_ratio(medium_period, i)
            long_avg = rolling_ratio(long_period, i)
            if short_avg is None or medium_avg is None or long_avg is None:
                reasons[i] = "NO_VARIATION"
                continue
            value = D(100) * (
                D(4) * short_avg + D(2) * medium_avg + long_avg
            ) / D(7)
            rows[i] = {"uo": value}

    elif indicator_id == "kst":
        roc_series: list[list[Decimal | None]] = []
        for roc_period, smooth_period in (
            (params["roc1"], params["sma1"]),
            (params["roc2"], params["sma2"]),
            (params["roc3"], params["sma3"]),
            (params["roc4"], params["sma4"]),
        ):
            roc_values: list[Decimal | None] = [None] * count
            for i in range(roc_period, count):
                previous = closes[i - roc_period]
                if previous != 0:
                    roc_values[i] = D(100) * (closes[i] - previous) / previous
            roc_series.append(_sma(roc_values, smooth_period))
        kst_values: list[Decimal | None] = [None] * count
        for i in range(count):
            components = [series[i] for series in roc_series]
            if all(value is not None for value in components):
                kst_values[i] = (
                    components[0] + D(2) * components[1]
                    + D(3) * components[2] + D(4) * components[3]
                )
        signal_values = _sma(kst_values, params["signal"])
        for i, (kst_value, signal_value) in enumerate(zip(kst_values, signal_values)):
            if kst_value is not None and signal_value is not None:
                rows[i] = {"kst": kst_value, "signal": signal_value}

    elif indicator_id == "trix":
        period = params["period"]
        ema1 = _ema(closes, period)
        ema2 = _ema(ema1, period)
        ema3 = _ema(ema2, period)
        for i in range(1, count):
            previous, current = ema3[i - 1], ema3[i]
            if previous is None or current is None:
                continue
            if previous == 0:
                reasons[i] = "NO_VARIATION"
                continue
            rows[i] = {"value": D(100) * (current - previous) / previous}

    elif indicator_id == "rsi":
        period = params["period"]
        gains: list[Decimal | None] = [None]
        losses: list[Decimal | None] = [None]
        for i in range(1, count):
            change = closes[i] - closes[i - 1]
            gains.append(max(change, D(0)))
            losses.append(max(-change, D(0)))
        avg_gain, avg_loss = _wilder(gains, period), _wilder(losses, period)
        for i, (gain, loss) in enumerate(zip(avg_gain, avg_loss)):
            if gain is None or loss is None:
                continue
            if gain == 0 and loss == 0:
                reasons[i] = "NO_VARIATION"
            elif loss == 0:
                rows[i] = {"value": D(100)}
            else:
                ratio = gain / loss
                rows[i] = {"value": D(100) - D(100) / (D(1) + ratio)}

    elif indicator_id == "stochastic":
        period, smooth_k, smooth_d = params["period"], params["smooth_k"], params["smooth_d"]
        raw: list[Decimal | None] = [None] * count
        for i in range(period - 1, count):
            highest, lowest = max(highs[i - period + 1:i + 1]), min(lows[i - period + 1:i + 1])
            if highest == lowest:
                reasons[i] = "NO_VARIATION"
            else:
                raw[i] = D(100) * (closes[i] - lowest) / (highest - lowest)
        slow_k, slow_d = _sma(raw, smooth_k), _sma(_sma(raw, smooth_k), smooth_d)
        for i in range(count):
            if slow_k[i] is not None and slow_d[i] is not None:
                rows[i] = {"percent_k": slow_k[i], "percent_d": slow_d[i]}

    elif indicator_id == "stoch_rsi":
        rsi_period, period = params["rsi_period"], params["period"]
        smooth_k, smooth_d = params["smooth_k"], params["smooth_d"]
        gains: list[Decimal | None] = [None]
        losses: list[Decimal | None] = [None]
        for i in range(1, count):
            change = closes[i] - closes[i - 1]
            gains.append(max(change, D(0)))
            losses.append(max(-change, D(0)))
        avg_gain, avg_loss = _wilder(gains, rsi_period), _wilder(losses, rsi_period)
        rsi: list[Decimal | None] = [None] * count
        for i, (gain, loss) in enumerate(zip(avg_gain, avg_loss)):
            if gain is None or loss is None:
                continue
            if gain == 0 and loss == 0:
                reasons[i] = "NO_VARIATION"
            elif loss == 0:
                rsi[i] = D(100)
            else:
                rsi[i] = D(100) - D(100) / (D(1) + gain / loss)
        raw: list[Decimal | None] = [None] * count
        for i in range(period - 1, count):
            window = rsi[i - period + 1:i + 1]
            if any(value is None for value in window):
                continue
            highest, lowest = max(window), min(window)
            if highest == lowest:
                reasons[i] = "NO_VARIATION"
            else:
                raw[i] = D(100) * (rsi[i] - lowest) / (highest - lowest)
        slow_k = _sma(raw, smooth_k)
        slow_d = _sma(slow_k, smooth_d)
        for i in range(count):
            if slow_k[i] is not None and slow_d[i] is not None:
                rows[i] = {"percent_k": slow_k[i], "percent_d": slow_d[i]}

    elif indicator_id == "adx":
        period = params["period"]
        tr_values: list[Decimal | None] = [None]
        plus_dm: list[Decimal | None] = [None]
        minus_dm: list[Decimal | None] = [None]
        for i in range(1, count):
            high_low = highs[i] - lows[i]
            previous_close = closes[i - 1]
            tr_values.append(max(
                high_low, abs(highs[i] - previous_close), abs(lows[i] - previous_close)
            ))
            up = highs[i] - highs[i - 1]
            down = lows[i - 1] - lows[i]
            plus_dm.append(up if up > down and up > 0 else D(0))
            minus_dm.append(down if down > up and down > 0 else D(0))
        smooth_tr = _wilder(tr_values, period)
        smooth_plus = _wilder(plus_dm, period)
        smooth_minus = _wilder(minus_dm, period)
        dx: list[Decimal | None] = [None] * count
        for i in range(count):
            if smooth_tr[i] is None:
                continue
            if smooth_tr[i] == 0:
                reasons[i] = "NO_VARIATION"
                continue
            plus_di = D(100) * smooth_plus[i] / smooth_tr[i]
            minus_di = D(100) * smooth_minus[i] / smooth_tr[i]
            denominator = plus_di + minus_di
            if denominator == 0:
                reasons[i] = "NO_VARIATION"
            else:
                dx[i] = D(100) * abs(plus_di - minus_di) / denominator
        adx = _wilder(dx, period)
        for i in range(count):
            if adx[i] is not None and smooth_tr[i] not in (None, D(0)):
                rows[i] = {
                    "adx": adx[i],
                    "plus_di": D(100) * smooth_plus[i] / smooth_tr[i],
                    "minus_di": D(100) * smooth_minus[i] / smooth_tr[i],
                }

    elif indicator_id == "cci":
        period = params["period"]
        typical = [_typical(c) for c in candles]
        means = _sma(typical, period)
        for i, mean in enumerate(means):
            if mean is None:
                continue
            window = typical[i - period + 1:i + 1]
            deviation = sum((abs(value - mean) for value in window), D(0)) / D(period)
            if deviation == 0:
                reasons[i] = "NO_VARIATION"
            else:
                rows[i] = {"value": (typical[i] - mean) / (D("0.015") * deviation)}

    elif indicator_id == "williams_r":
        period = params["period"]
        for i in range(period - 1, count):
            highest, lowest = max(highs[i - period + 1:i + 1]), min(lows[i - period + 1:i + 1])
            if highest == lowest:
                reasons[i] = "NO_VARIATION"
            else:
                rows[i] = {"value": -D(100) * (highest - closes[i]) / (highest - lowest)}

    elif indicator_id == "roc":
        period = params["period"]
        for i in range(period, count):
            prior = closes[i - period]
            rows[i] = {"value": D(100) * (closes[i] / prior - D(1))}

    elif indicator_id == "bollinger":
        period, multiplier = params["period"], params["multiplier"]
        middle = _sma(closes, period)
        for i, mean in enumerate(middle):
            if mean is None:
                continue
            window = closes[i - period + 1:i + 1]
            variance = sum(((value - mean) ** 2 for value in window), D(0)) / D(period)
            deviation = variance.sqrt()
            if deviation == 0:
                reasons[i] = "NO_VARIATION"
                continue
            rows[i] = {
                "upper": mean + multiplier * deviation,
                "middle": mean,
                "lower": mean - multiplier * deviation,
            }

    elif indicator_id == "range_expansion":
        period = params["period"]
        tr = _true_ranges(candles)
        tr_sma = _sma(tr, period)
        for i, average in enumerate(tr_sma):
            if average is None:
                continue
            if average == 0:
                reasons[i] = "NO_VARIATION"
                continue
            rows[i] = {"true_range": tr[i], "tr_sma": average}

    elif indicator_id == "atr_expansion":
        period = params["period"]
        atr = _wilder(_true_ranges(candles), period)
        atr_sma = _sma(atr, period)
        for i, (current_atr, average_atr) in enumerate(zip(atr, atr_sma)):
            if current_atr is None or average_atr is None:
                continue
            if current_atr == 0 or average_atr == 0:
                reasons[i] = "NO_VARIATION"
                continue
            rows[i] = {"atr": current_atr, "atr_sma": average_atr}

    elif indicator_id in {"atr", "keltner"}:
        tr = _true_ranges(candles)
        atr_period = params["period"] if indicator_id == "atr" else params["atr_period"]
        atr = _wilder(tr, atr_period)
        if indicator_id == "atr":
            for i, value in enumerate(atr):
                if value is not None:
                    if value == 0:
                        reasons[i] = "NO_VARIATION"
                    else:
                        rows[i] = {"value": value}
        else:
            middle = _ema(closes, params["ema_period"])
            multiplier = params["multiplier"]
            for i in range(count):
                if atr[i] is not None and middle[i] is not None:
                    if atr[i] == 0:
                        reasons[i] = "NO_VARIATION"
                        continue
                    rows[i] = {
                        "upper": middle[i] + multiplier * atr[i],
                        "middle": middle[i],
                        "lower": middle[i] - multiplier * atr[i],
                    }

    elif indicator_id == "obv":
        running = D(0)
        volume_unit = volume_semantics = None
        valid_prefix = True
        for i, candle in enumerate(candles):
            if not _volume_window_ok([candle]):
                valid_prefix = False
            elif volume_unit is None:
                volume_unit, volume_semantics = candle.volume_unit, candle.volume_semantics
            elif (candle.volume_unit, candle.volume_semantics) != (volume_unit, volume_semantics):
                valid_prefix = False
            if not valid_prefix:
                reasons[i] = "UNVERIFIED"
                continue
            if i:
                if closes[i] > closes[i - 1]:
                    running += candle.volume
                elif closes[i] < closes[i - 1]:
                    running -= candle.volume
            rows[i] = {"value": running}

    elif indicator_id == "ad_slope":
        period = params["period"]
        ad_values: list[Decimal] = []
        volume_unit = volume_semantics = None
        valid_prefix = True
        for i, candle in enumerate(candles):
            if not _volume_window_ok([candle]):
                valid_prefix = False
            elif volume_unit is None:
                volume_unit, volume_semantics = candle.volume_unit, candle.volume_semantics
            elif (candle.volume_unit, candle.volume_semantics) != (volume_unit, volume_semantics):
                valid_prefix = False
            if not valid_prefix:
                reasons[i] = "UNVERIFIED"
                ad_values.append(D(0))
                continue
            contribution = D(0)
            if candle.high != candle.low:
                multiplier = (
                    (candle.close - candle.low) - (candle.high - candle.close)
                ) / (candle.high - candle.low)
                contribution = multiplier * candle.volume
            ad_values.append((ad_values[-1] if ad_values else D(0)) + contribution)
            if i >= period:
                window = ad_values[i - period:i + 1]
                x_mean = D(period) / D(2)
                y_mean = sum(window, D(0)) / D(period + 1)
                denominator = sum(((D(x) - x_mean) ** 2 for x in range(period + 1)), D(0))
                numerator = sum(
                    ((D(x) - x_mean) * (window[x] - y_mean) for x in range(period + 1)),
                    D(0),
                )
                rows[i] = {"ad_slope": numerator / denominator}

    elif indicator_id == "volume_oscillator":
        fast_period, slow_period, signal_period = params["fast"], params["slow"], params["signal"]
        fast_values: list[Decimal | None] = [None] * count
        slow_values: list[Decimal | None] = [None] * count
        for i in range(count):
            fast_window = candles[max(0, i - fast_period + 1):i + 1]
            slow_window = candles[max(0, i - slow_period + 1):i + 1]
            if len(fast_window) == fast_period and _volume_window_ok(fast_window):
                fast_values[i] = sum((item.volume for item in fast_window), D(0)) / D(fast_period)
            if len(slow_window) == slow_period and _volume_window_ok(slow_window):
                slow_values[i] = sum((item.volume for item in slow_window), D(0)) / D(slow_period)
        oscillator: list[Decimal | None] = [None] * count
        for i, (fast_value, slow_value) in enumerate(zip(fast_values, slow_values)):
            if fast_value is None or slow_value is None:
                continue
            if slow_value == 0:
                reasons[i] = "NO_VARIATION"
                continue
            oscillator[i] = ((fast_value - slow_value) / slow_value) * D(100)
        signal_values = _sma(oscillator, signal_period)
        for i, (value, signal_value) in enumerate(zip(oscillator, signal_values)):
            if value is not None and signal_value is not None:
                rows[i] = {"volume_osc": value, "signal": signal_value}

    elif indicator_id == "obv_slope":
        period = params["period"]
        obv_values: list[Decimal] = []
        volume_unit = volume_semantics = None
        valid_prefix = True
        for i, candle in enumerate(candles):
            if not _volume_window_ok([candle]):
                valid_prefix = False
            elif volume_unit is None:
                volume_unit, volume_semantics = candle.volume_unit, candle.volume_semantics
            elif (candle.volume_unit, candle.volume_semantics) != (volume_unit, volume_semantics):
                valid_prefix = False
            if not valid_prefix:
                reasons[i] = "UNVERIFIED"
                obv_values.append(D(0))
                continue
            delta = D(0)
            if i:
                if closes[i] > closes[i - 1]:
                    delta = candle.volume
                elif closes[i] < closes[i - 1]:
                    delta = -candle.volume
            obv_values.append((obv_values[-1] if obv_values else D(0)) + delta)
            if i >= period:
                window = obv_values[i - period:i + 1]
                x_mean = D(period) / D(2)
                y_mean = sum(window, D(0)) / D(period + 1)
                denominator = sum(((D(x) - x_mean) ** 2 for x in range(period + 1)), D(0))
                numerator = sum(
                    ((D(x) - x_mean) * (window[x] - y_mean) for x in range(period + 1)),
                    D(0),
                )
                rows[i] = {"obv_slope": numerator / denominator}

    elif indicator_id == "vwap":
        running_pv, running_volume = D(0), D(0)
        current_day = None
        session_unit = session_semantics = None
        session_valid = True
        for i, candle in enumerate(candles):
            # Weekly/monthly bars cannot represent the intraday UTC-day session
            # required by this VWAP contract.
            if candle.timeframe in {"1w", "1M"}:
                reasons[i] = "UNVERIFIED"
                continue
            day = candle.start.astimezone(timezone.utc).date()
            if day != current_day:
                current_day = day
                running_pv, running_volume = D(0), D(0)
                session_unit, session_semantics = candle.volume_unit, candle.volume_semantics
                # A daily cumulative VWAP is only canonical when the supplied
                # session begins at 00:00 UTC. A mid-session first bar (including
                # a post-gap segment) is a partial window, not a complete session.
                session_valid = (
                    candle.start.hour == 0
                    and candle.start.minute == 0
                    and candle.start.second == 0
                    and candle.start.microsecond == 0
                )
            if not _volume_window_ok([candle]) or (
                session_unit != candle.volume_unit or session_semantics != candle.volume_semantics
            ):
                # Once any candle in a UTC session has incompatible or unknown
                # volume semantics, the cumulative VWAP is incomplete for the
                # remainder of that session. Recover only at the next UTC reset.
                session_valid = False
            if not session_valid:
                reasons[i] = "UNVERIFIED"
                continue
            running_pv += _typical(candle) * candle.volume
            running_volume += candle.volume
            if running_volume == 0:
                reasons[i] = "NO_VARIATION"
            else:
                rows[i] = {"value": running_pv / running_volume}

    elif indicator_id == "mfi":
        period = params["period"]
        typical = [_typical(c) for c in candles]
        positive: list[Decimal | None] = [None]
        negative: list[Decimal | None] = [None]
        for i in range(1, count):
            if _volume_window_ok([candles[i]]):
                flow = typical[i] * candles[i].volume
                positive.append(flow if typical[i] > typical[i - 1] else D(0))
                negative.append(flow if typical[i] < typical[i - 1] else D(0))
            else:
                positive.append(None)
                negative.append(None)
        for i in range(period, count):
            window_candles = candles[i - period + 1:i + 1]
            pos_window = positive[i - period + 1:i + 1]
            neg_window = negative[i - period + 1:i + 1]
            if not _volume_window_ok(window_candles) or any(
                value is None for value in pos_window + neg_window
            ):
                reasons[i] = "UNVERIFIED"
                continue
            pos = sum(pos_window, D(0))
            neg = sum(neg_window, D(0))
            if pos + neg == 0:
                reasons[i] = "NO_VARIATION"
            elif neg == 0:
                rows[i] = {"value": D(100)}
            else:
                ratio = pos / neg
                rows[i] = {"value": D(100) - D(100) / (D(1) + ratio)}

    elif indicator_id == "cmf":
        period = params["period"]
        for i in range(period - 1, count):
            window = candles[i - period + 1:i + 1]
            if not _volume_window_ok(window):
                reasons[i] = "UNVERIFIED"
                continue
            total_volume = sum((c.volume for c in window), D(0))
            if total_volume == 0 or all(c.high == c.low for c in window):
                reasons[i] = "NO_VARIATION"
                continue
            flow_volume = D(0)
            for c in window:
                # A zero-range candle contributes zero money-flow volume;
                # it does not invalidate otherwise usable candles in the window.
                if c.high == c.low:
                    continue
                multiplier = ((c.close - c.low) - (c.high - c.close)) / (c.high - c.low)
                flow_volume += multiplier * c.volume
            rows[i] = {"value": flow_volume / total_volume}

    elif indicator_id == "volume_sma":
        period = params["period"]
        volumes = [
            candle.volume if _volume_window_ok([candle]) else None
            for candle in candles
        ]
        series = _sma(volumes, period)
        for i, value in enumerate(series):
            if value is not None:
                if _volume_window_ok(candles[i - period + 1:i + 1]):
                    rows[i] = {"value": value}
                else:
                    reasons[i] = "UNVERIFIED"

    elif indicator_id == "ichimoku":
        conversion, base, span_b = params["conversion"], params["base"], params["span_b"]
        tenkan: list[Decimal | None] = [None] * count
        kijun: list[Decimal | None] = [None] * count
        senkou_b: list[Decimal | None] = [None] * count
        for i in range(conversion - 1, count):
            tenkan[i] = (max(highs[i - conversion + 1:i + 1]) + min(lows[i - conversion + 1:i + 1])) / D(2)
        for i in range(base - 1, count):
            kijun[i] = (max(highs[i - base + 1:i + 1]) + min(lows[i - base + 1:i + 1])) / D(2)
        for i in range(span_b - 1, count):
            senkou_b[i] = (max(highs[i - span_b + 1:i + 1]) + min(lows[i - span_b + 1:i + 1])) / D(2)
        for i in range(count):
            if tenkan[i] is not None and kijun[i] is not None and senkou_b[i] is not None:
                rows[i] = {
                    "tenkan": tenkan[i],
                    "kijun": kijun[i],
                    "span_a": (tenkan[i] + kijun[i]) / D(2),
                    "span_b": senkou_b[i],
                }

    elif indicator_id == "vortex":
        period = params["period"]
        true_ranges = _true_ranges(candles)
        for i in range(period, count):
            positive_movement = D(0)
            negative_movement = D(0)
            true_range_total = D(0)
            for current in range(i - period + 1, i + 1):
                previous = current - 1
                positive_movement += abs(highs[current] - lows[previous])
                negative_movement += abs(lows[current] - highs[previous])
                true_range_total += true_ranges[current]
            if true_range_total == 0:
                reasons[i] = "NO_VARIATION"
                continue
            rows[i] = {
                "vortex_plus": positive_movement / true_range_total,
                "vortex_minus": negative_movement / true_range_total,
            }

    elif indicator_id == "linear_regression":
        period = params["period"]
        # OLS slope of close against equally spaced candle indices.
        x_mean = D(period - 1) / D(2)
        denominator = sum(((D(x) - x_mean) ** 2 for x in range(period)), D(0))
        for i in range(period - 1, count):
            window = closes[i - period + 1:i + 1]
            y_mean = sum(window, D(0)) / D(period)
            numerator = sum(
                ((D(x) - x_mean) * (window[x] - y_mean) for x in range(period)),
                D(0),
            )
            rows[i] = {"slope": numerator / denominator}

    elif indicator_id == "aroon":
        period = params["period"]
        for i in range(period - 1, count):
            window_highs = highs[i - period + 1:i + 1]
            window_lows = lows[i - period + 1:i + 1]
            # Most recent equal extreme wins, making the tie rule explicit.
            high_index = max(range(period), key=lambda offset: (window_highs[offset], offset))
            low_index = min(range(period), key=lambda offset: (window_lows[offset], -offset))
            rows[i] = {
                "aroon_up": D(high_index + 1) * D(100) / D(period),
                "aroon_down": D(low_index + 1) * D(100) / D(period),
            }

    return rows, reasons


def _prepare_segments(candles: list[Candle]) -> list[list[Candle]]:
    closed: list[Candle] = []
    for candle in candles:
        if candle.state != "CLOSED":
            continue
        try:
            # Use the normalized, validated value object. Validation accepts ISO
            # timestamp strings, so retaining the raw input here would later break
            # UTC session arithmetic and deterministic serialization.
            closed.append(candle.validated())
        except CandleValidationError as exc:
            raise IndicatorInputError(f"invalid_candle:{exc}") from exc
    if not closed:
        return []
    identity = (
        closed[0].market_id, closed[0].source_id, closed[0].market_type,
        closed[0].contract_id, closed[0].quote_currency, closed[0].timeframe,
    )
    for previous, current in zip(closed, closed[1:]):
        current_identity = (
            current.market_id, current.source_id, current.market_type,
            current.contract_id, current.quote_currency, current.timeframe,
        )
        if current_identity != identity:
            raise IndicatorInputError("mixed_market_or_timeframe_inputs")
        if current.start <= previous.start:
            raise IndicatorInputError("duplicate_or_out_of_order_candles")
    segments: list[list[Candle]] = []
    for candle in closed:
        if not segments or segments[-1][-1].end != candle.start:
            segments.append([candle])
        else:
            segments[-1].append(candle)
    return segments


def _lineage_indices(
    indicator_id: str,
    candles: list[Candle],
    index: int,
    params: dict[str, Any],
) -> list[int]:
    """Return indices of the candles that can contribute to this output.

    Recursive indicators retain their complete segment history because their
    current smoothed/cumulative value depends on prior state. Rolling indicators
    retain only the exact bounded dependency window. VWAP is scoped to the
    current UTC-day session.
    """
    if indicator_id == "vwap":
        current_day = candles[index].start.astimezone(timezone.utc).date()
        for candidate in range(index, -1, -1):
            if candles[candidate].start.astimezone(timezone.utc).date() != current_day:
                return list(range(candidate + 1, index + 1))
        return list(range(0, index + 1))

    if indicator_id == "dpo":
        period = params["period"]
        # The displaced close lies inside the current SMA window for v1.
        start = max(0, index - period + 1)
        return list(range(start, index + 1))

    if indicator_id == "roc":
        prior_index = index - params["period"]
        return [prior_index, index] if prior_index >= 0 else list(range(index + 1))

    lookback = None
    if indicator_id in {"sma", "cci", "williams_r", "bollinger", "cmf", "volume_sma"}:
        lookback = params["period"]
    elif indicator_id == "wma":
        lookback = params["period"]
    elif indicator_id == "donchian":
        # Prior completed channel plus current candle identity/close.
        lookback = params["period"] + 1
    elif indicator_id == "stochastic":
        lookback = params["period"] + params["smooth_k"] + params["smooth_d"] - 2
    elif indicator_id == "ichimoku":
        lookback = params["span_b"]
    elif indicator_id == "mfi":
        # Money-flow direction for the first candle in the rolling window
        # compares against the immediately preceding candle.
        lookback = params["period"] + 1
    elif indicator_id in {"aroon", "linear_regression"}:
        lookback = params["period"]
    elif indicator_id in {"vortex", "obv_slope", "range_expansion"}:
        lookback = params["period"] + 1
    elif indicator_id == "ultimate_oscillator":
        lookback = params["long"] + 1
    elif indicator_id == "kst":
        component_lookbacks = [
            params["roc1"] + params["sma1"] - 1,
            params["roc2"] + params["sma2"] - 1,
            params["roc3"] + params["sma3"] - 1,
            params["roc4"] + params["sma4"] - 1,
        ]
        lookback = max(component_lookbacks) + params["signal"] - 1
    elif indicator_id == "awesome_oscillator":
        lookback = params["slow"]
    elif indicator_id == "volume_oscillator":
        lookback = params["slow"] + params["signal"] - 1
    if lookback is None:
        # EMA, MACD, PPO, TRIX, ADX, RSI, Stoch RSI, ATR, Keltner and OBV
        # carry recursive state from the start of the contiguous segment.
        return list(range(index + 1))
    start = max(0, index - lookback + 1)
    return list(range(start, index + 1))


def calculate_indicator(
    indicator_id: str,
    candles: list[Candle],
    parameters: dict[str, Any] | None = None,
) -> list[IndicatorPoint]:
    """Calculate one registered indicator over ordered CLOSED candles only.

    Gaps split the input into independent windows. The function never fills gaps,
    reads future candles, persists results, or turns missing values into zero.
    """
    params = _parameters(indicator_id, parameters)
    segments = _prepare_segments(candles)
    points: list[IndicatorPoint] = []
    output_units = {
        "sma": "PRICE", "ema": "PRICE", "macd": "PRICE", "ppo": "PERCENT",
        "adx": "INDEX_0_100", "ichimoku": "PRICE", "rsi": "INDEX_0_100",
        "ultimate_oscillator": "INDEX_0_100",
        "force_index": "PRICE_TIMES_SOURCE_VOLUME",
        "trix": "PERCENT", "dpo": "PRICE", "awesome_oscillator": "PRICE",
        "fisher": "DIMENSIONLESS", "kst": "PERCENT",
        "stochastic": "INDEX_0_100", "stoch_rsi": "INDEX_0_100",
        "cci": "DIMENSIONLESS", "williams_r": "INDEX_MINUS_100_0",
        "roc": "PERCENT", "bollinger": "PRICE", "atr": "PRICE",
        "keltner": "PRICE", "obv": "SOURCE_VOLUME",
        "vwap": "PRICE", "mfi": "INDEX_0_100", "cmf": "INDEX_MINUS_1_1",
        "volume_sma": "SOURCE_VOLUME",
    }
    output_units["dema"] = "PRICE"
    output_units["tema"] = "PRICE"
    output_units["wma"] = "PRICE"
    output_units["donchian"] = "PRICE"
    output_units["aroon"] = "INDEX_0_100"
    output_units["vortex"] = "DIMENSIONLESS"
    output_units["linear_regression"] = "PRICE_PER_CANDLE"
    output_units["obv_slope"] = "SOURCE_VOLUME_PER_CANDLE"
    output_units["range_expansion"] = "PRICE"
    output_units["atr_expansion"] = "PRICE"
    output_units["volume_oscillator"] = "PERCENT"
    output_units["ad_slope"] = "SOURCE_VOLUME_PER_CANDLE"
    with localcontext() as ctx:
        ctx.prec = COMPUTE_PRECISION
        for segment_index, segment in enumerate(segments):
            rows, reasons = _calculate_segment(indicator_id, segment, params)
            for point_index, (candle, row, reason) in enumerate(zip(segment, rows, reasons)):
                status = "READY" if row is not None else (reason or "INSUFFICIENT_HISTORY")
                values = {
                    key: _round_output(value) for key, value in (row or {}).items()
                }
                dependency_indices = _lineage_indices(indicator_id, segment, point_index, params)
                consumed = [segment[index] for index in dependency_indices]
                lineage = tuple(
                    item_id
                    for item in consumed
                    for item_id in ((item.candle_id,) + tuple(item.parent_ids))
                )
                points.append(IndicatorPoint(
                    candle_id=candle.candle_id,
                    market_id=candle.market_id,
                    source_id=candle.source_id,
                    timeframe=candle.timeframe,
                    evaluated_at=candle.evaluated_at,
                    indicator_id=indicator_id,
                    formula_id=f"radar.indicator.{indicator_id}",
                    formula_version=FORMULA_VERSION,
                    parameters=dict(params),
                    status=status,
                    values=values,
                    input_candle_ids=lineage,
                    market_type=candle.market_type,
                    contract_id=candle.contract_id,
                    quote_currency=candle.quote_currency,
                    source_ts=candle.source_ts,
                    received_at=candle.received_at,
                    interval_start=consumed[0].start,
                    interval_end=candle.end,
                    input_count=len(consumed),
                    volume_unit=candle.volume_unit,
                    volume_semantics=candle.volume_semantics,
                    missing_interval_state="GAP_RESET" if segment_index > 0 else "CONTIGUOUS",
                    output_unit=output_units[indicator_id],
                    display_shift_periods=26 if indicator_id == "ichimoku" else 0,
                    value_display_shift_periods=(
                        {"tenkan": 0, "kijun": 0, "span_a": 26, "span_b": 26}
                        if indicator_id == "ichimoku" else {}
                    ),
                    input_provenance=tuple({
                        "candle_id": item.candle_id,
                        "parent_ids": tuple(item.parent_ids),
                        "source_id": item.source_id,
                        "market_id": item.market_id,
                        "market_type": item.market_type,
                        "contract_id": item.contract_id,
                        "quote_currency": item.quote_currency,
                        "source_ts": item.source_ts,
                        "received_at": item.received_at,
                        "evaluated_at": item.evaluated_at,
                        "interval_start": item.start,
                        "interval_end": item.end,
                        "state": item.state,
                        "origin": item.origin,
                        "data_state": item.data_state,
                        "capability_status": item.capability_status,
                        "volume_unit": item.volume_unit,
                        "volume_semantics": item.volume_semantics,
                    } for item in consumed),
                ))
    return points
