"""UTC normalization and provenance calculations for external observations."""
from __future__ import annotations

from datetime import datetime, timezone
import math
from typing import Any


def parse_utc(value: str | datetime) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    else:
        raise TypeError("timestamp_must_be_datetime_or_iso_string")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("naive_timestamp_rejected")
    return parsed.astimezone(timezone.utc)


def utc_iso(value: str | datetime) -> str:
    return parse_utc(value).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def normalize_observation(
    raw: dict[str, Any], *, received_at: datetime | str | None = None,
    clock_skew_tolerance_seconds: float = 5.0,
) -> dict[str, Any]:
    if clock_skew_tolerance_seconds < 0:
        raise ValueError("clock_skew_tolerance_must_be_nonnegative")
    received = parse_utc(received_at or raw.get("received_at") or datetime.now(timezone.utc))
    source_value = raw.get("source_ts")
    source = parse_utc(source_value) if source_value else None
    age = (received - source).total_seconds() if source else None
    skew = age is not None and age < -clock_skew_tolerance_seconds
    return {
        **raw,
        "source_ts": utc_iso(source) if source else None,
        "received_at": utc_iso(received),
        # Negative age is not stored as an age; the original timestamps and
        # explicit skew flag preserve the evidence without corrupting metrics.
        "data_age_seconds": max(0.0, age) if age is not None and not skew else None,
        "clock_skew_suspected": bool(skew),
    }


def normalize_ohlcv_row(row: dict[str, Any]) -> dict[str, Any]:
    values = [row.get(key) for key in ("open", "high", "low", "close")]
    if any(value is None for value in values):
        raise ValueError("ohlcv_missing_price")
    try:
        o, h, l, c = (float(value) for value in values)
    except (TypeError, ValueError) as exc:
        raise ValueError("ohlcv_non_numeric_price") from exc
    if not all(math.isfinite(value) for value in (o, h, l, c)):
        raise ValueError("ohlcv_non_finite_price")
    if min(o, h, l, c) <= 0 or h < max(o, l, c) or l > min(o, h, c):
        raise ValueError("ohlcv_invalid_ohlc_relationship")
    volume = row.get("volume")
    if volume is not None:
        try:
            volume = float(volume)
        except (TypeError, ValueError) as exc:
            raise ValueError("ohlcv_non_numeric_volume") from exc
        if not math.isfinite(volume):
            raise ValueError("ohlcv_non_finite_volume")
        if volume < 0:
            raise ValueError("ohlcv_negative_volume")
    return {**row, "open": o, "high": h, "low": l, "close": c,
            "volume": volume}
