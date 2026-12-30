"""Canonical UTC candle timeframes and strict derived 10-minute aggregation.

This module is deliberately provider-neutral and performs no network or database I/O.
Intervals are half-open [start, end). A 10m candle is derived only from two complete,
closed 5m parents with matching instrument/source identity. CLOSED eligibility is evaluated
against the interval end at the supplied evaluation instant; it is never inferred from a label.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from typing import Final

UTC = timezone.utc
CANONICAL_TIMEFRAMES: Final[tuple[str, ...]] = (
    "1m", "5m", "15m", "30m", "1h", "4h", "6h", "12h", "1d", "1w", "1M"
)
DERIVED_TIMEFRAMES: Final[tuple[str, ...]] = ("10m",)
_FIXED_SECONDS: Final[dict[str, int]] = {
    "1m": 60, "5m": 300, "10m": 600, "15m": 900, "30m": 1800,
    "1h": 3600, "4h": 14400, "6h": 21600, "12h": 43200, "1d": 86400,
}


class CandleValidationError(ValueError):
    """Raised when a candle violates the canonical candle contract."""


def _utc(value: datetime | str, field: str) -> datetime:
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise CandleValidationError(f"{field}_invalid_iso_timestamp") from exc
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise CandleValidationError(f"{field}_must_be_timezone_aware")
    return value.astimezone(UTC)


def _decimal(value: Decimal | str | int, field: str) -> Decimal:
    try:
        number = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise CandleValidationError(f"{field}_invalid_decimal") from exc
    if not number.is_finite():
        raise CandleValidationError(f"{field}_non_finite")
    return number


def interval_bounds(value: datetime | str, timeframe: str) -> tuple[datetime, datetime]:
    """Return UTC-aligned [start, end) boundaries for a canonical timeframe."""
    instant = _utc(value, "timestamp")
    if timeframe not in CANONICAL_TIMEFRAMES and timeframe not in DERIVED_TIMEFRAMES:
        raise CandleValidationError("unknown_timeframe")
    if timeframe == "1M":
        start = instant.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if start.month == 12:
            end = start.replace(year=start.year + 1, month=1)
        else:
            end = start.replace(month=start.month + 1)
        return start, end
    if timeframe == "1w":
        day = instant.date()
        monday = day - timedelta(days=day.weekday())
        start = datetime(monday.year, monday.month, monday.day, tzinfo=UTC)
        return start, start + timedelta(days=7)
    seconds = _FIXED_SECONDS[timeframe]
    epoch = datetime(1970, 1, 1, tzinfo=UTC)
    elapsed = int((instant - epoch).total_seconds())
    start = epoch + timedelta(seconds=(elapsed // seconds) * seconds)
    return start, start + timedelta(seconds=seconds)


@dataclass(frozen=True, slots=True)
class Candle:
    candle_id: str
    market_id: str
    source_id: str
    market_type: str
    contract_id: str | None
    quote_currency: str | None
    timeframe: str
    start: datetime | str
    end: datetime | str
    open: Decimal | str | int
    high: Decimal | str | int
    low: Decimal | str | int
    close: Decimal | str | int
    volume: Decimal | str | int | None
    volume_unit: str | None
    volume_semantics: str | None
    state: str
    kind: str
    origin: str
    data_state: str
    capability_status: str
    source_ts: datetime | str
    received_at: datetime | str
    evaluated_at: datetime | str
    parent_ids: tuple[str, ...] = ()
    derivation_version: str | None = None

    def validated(self) -> "Candle":
        start = _utc(self.start, "start")
        end = _utc(self.end, "end")
        source_ts = _utc(self.source_ts, "source_ts")
        received_at = _utc(self.received_at, "received_at")
        evaluated_at = _utc(self.evaluated_at, "evaluated_at")
        if not self.candle_id or not self.market_id or not self.source_id:
            raise CandleValidationError("candle_identity_missing")
        if end <= start:
            raise CandleValidationError("candle_interval_invalid")
        if self.timeframe not in CANONICAL_TIMEFRAMES and self.timeframe not in DERIVED_TIMEFRAMES:
            raise CandleValidationError("unknown_timeframe")
        expected_start, expected_end = interval_bounds(start, self.timeframe)
        if start != expected_start or end != expected_end:
            raise CandleValidationError("candle_interval_alignment_invalid")
        if self.state not in {"OPEN", "CLOSED"}:
            raise CandleValidationError("candle_state_invalid")
        # A record cannot become CLOSED before the half-open interval has ended.
        # This is the temporal no-look-ahead boundary consumed by indicators.
        if self.state == "CLOSED" and evaluated_at < end:
            raise CandleValidationError("closed_candle_evaluated_before_interval_end")
        if self.kind not in {"NATIVE", "DERIVED"}:
            raise CandleValidationError("candle_kind_invalid")
        if self.timeframe in DERIVED_TIMEFRAMES:
            if self.kind != "DERIVED":
                raise CandleValidationError("derived_timeframe_cannot_be_native")
            if len(self.parent_ids) != 2 or not self.derivation_version:
                raise CandleValidationError("derived_candle_lineage_incomplete")
        else:
            if self.kind != "NATIVE":
                raise CandleValidationError("native_timeframe_cannot_be_derived")
            if self.parent_ids or self.derivation_version is not None:
                raise CandleValidationError("native_candle_cannot_have_derived_lineage")
        if self.origin not in {"LIVE", "MOCK", "TEST_FIXTURE", "ADAPTER_REQUIRED"}:
            raise CandleValidationError("candle_origin_invalid")
        if self.data_state not in {"LIVE", "DELAYED", "PARTIAL", "MOCK", "TEST_FIXTURE", "ADAPTER_REQUIRED", "UNAVAILABLE"}:
            raise CandleValidationError("candle_data_state_invalid")
        if self.capability_status not in {"SUPPORTED", "PARTIAL", "UNSUPPORTED", "UNTESTED", "GEO_BLOCKED", "ERROR"}:
            raise CandleValidationError("candle_capability_status_invalid")
        prices = {name: _decimal(getattr(self, name), name) for name in ("open", "high", "low", "close")}
        if any(value <= 0 for value in prices.values()):
            raise CandleValidationError("candle_price_must_be_positive")
        if prices["high"] < max(prices.values()) or prices["low"] > min(prices.values()):
            raise CandleValidationError("candle_ohlc_relationship_invalid")
        volume = None if self.volume is None else _decimal(self.volume, "volume")
        if volume is not None and volume < 0:
            raise CandleValidationError("candle_volume_negative")
        if (self.volume_unit is None) != (self.volume_semantics is None):
            raise CandleValidationError("candle_volume_metadata_incomplete")
        return Candle(
            candle_id=self.candle_id, market_id=self.market_id, source_id=self.source_id,
            market_type=self.market_type, contract_id=self.contract_id,
            quote_currency=self.quote_currency, timeframe=self.timeframe,
            start=start, end=end, open=prices["open"], high=prices["high"],
            low=prices["low"], close=prices["close"], volume=volume,
            volume_unit=self.volume_unit, volume_semantics=self.volume_semantics,
            state=self.state, kind=self.kind, origin=self.origin, data_state=self.data_state,
            capability_status=self.capability_status, source_ts=source_ts,
            received_at=received_at, evaluated_at=evaluated_at,
            parent_ids=tuple(self.parent_ids), derivation_version=self.derivation_version,
        )


@dataclass(frozen=True, slots=True)
class DerivedCandleResult:
    candle: Candle | None
    status: str
    reason_code: str | None
    gap_start: datetime | None
    gap_end: datetime | None


def derive_10m(first: Candle | None, second: Candle | None, *, evaluated_at: datetime | str) -> DerivedCandleResult:
    """Build one 10m candle from exactly two consecutive closed 5m parents.

    If either parent is absent/invalid, no candle is returned and a gap is preserved.
    OHLC may be derived when volume semantics are unknown; volume then remains null.
    """
    eval_at = _utc(evaluated_at, "evaluated_at")
    if first is None or second is None:
        present = first or second
        if present is None:
            return DerivedCandleResult(None, "GAP", "both_5m_parents_missing", None, None)
        try:
            p = present.validated()
            bucket_start, bucket_end = interval_bounds(p.start, "10m")
        except CandleValidationError as exc:
            try:
                bucket_start, bucket_end = interval_bounds(present.start, "10m")
            except CandleValidationError:
                bucket_start, bucket_end = None, None
            return DerivedCandleResult(None, "GAP", f"invalid_5m_parent:{exc}", bucket_start, bucket_end)
        return DerivedCandleResult(None, "GAP", "5m_parent_missing", bucket_start, bucket_end)

    try:
        a = first.validated()
    except CandleValidationError as exc:
        try:
            bucket_start, bucket_end = interval_bounds(first.start, "10m")
        except CandleValidationError:
            bucket_start, bucket_end = None, None
        return DerivedCandleResult(None, "GAP", f"invalid_5m_parent:{exc}", bucket_start, bucket_end)
    try:
        b = second.validated()
    except CandleValidationError as exc:
        bucket_start, bucket_end = interval_bounds(a.start, "10m")
        return DerivedCandleResult(None, "GAP", f"invalid_5m_parent:{exc}", bucket_start, bucket_end)
    start, end = interval_bounds(a.start, "10m")
    if eval_at < end:
        return DerivedCandleResult(
            None, "GAP", "derived_interval_evaluated_before_close", start, end
        )
    expected_second = start + timedelta(minutes=5)
    expected_end_a = expected_second
    expected_end_b = end

    if a.timeframe != "5m" or b.timeframe != "5m":
        raise CandleValidationError("derived_10m_requires_5m_parents")
    if a.state != "CLOSED" or b.state != "CLOSED":
        return DerivedCandleResult(None, "GAP", "open_parent_not_eligible", start, end)
    if a.kind != "NATIVE" or b.kind != "NATIVE":
        raise CandleValidationError("derived_10m_requires_native_5m_parents")
    if a.start != start or a.end != expected_end_a or b.start != expected_second or b.end != expected_end_b:
        return DerivedCandleResult(None, "GAP", "5m_parent_alignment_invalid", start, end)
    identity_a = (a.market_id, a.source_id, a.market_type, a.contract_id, a.quote_currency)
    identity_b = (b.market_id, b.source_id, b.market_type, b.contract_id, b.quote_currency)
    if identity_a != identity_b:
        raise CandleValidationError("derived_10m_parent_identity_mismatch")
    if a.origin != b.origin or a.data_state != b.data_state or a.capability_status != b.capability_status:
        raise CandleValidationError("derived_10m_parent_state_mismatch")
    if a.origin not in {"LIVE", "TEST_FIXTURE"}:
        raise CandleValidationError("derived_10m_parent_origin_not_eligible")
    if a.data_state not in {"LIVE", "DELAYED", "TEST_FIXTURE"}:
        raise CandleValidationError("derived_10m_parent_data_state_not_eligible")
    if a.capability_status != "SUPPORTED" and a.origin != "TEST_FIXTURE":
        raise CandleValidationError("derived_10m_parent_capability_not_supported")

    volume_compatible = (
        a.volume is not None and b.volume is not None
        and a.volume_unit is not None and b.volume_unit is not None
        and a.volume_semantics is not None and b.volume_semantics is not None
        and a.volume_unit == b.volume_unit
        and a.volume_semantics == b.volume_semantics
    )
    volume = a.volume + b.volume if volume_compatible else None
    volume_unit = a.volume_unit if volume_compatible else None
    volume_semantics = a.volume_semantics if volume_compatible else None
    parent_ids = (a.candle_id, b.candle_id)
    digest = sha256("|".join(parent_ids).encode("utf-8")).hexdigest()[:16]
    candle = Candle(
        candle_id=f"10m:{a.market_id}:{start.isoformat()}:{digest}",
        market_id=a.market_id, source_id=a.source_id, market_type=a.market_type,
        contract_id=a.contract_id, quote_currency=a.quote_currency,
        timeframe="10m", start=start, end=end, open=a.open,
        high=max(a.high, b.high), low=min(a.low, b.low), close=b.close,
        volume=volume, volume_unit=volume_unit, volume_semantics=volume_semantics,
        state="CLOSED", kind="DERIVED", origin=a.origin, data_state=a.data_state,
        capability_status=a.capability_status,
        source_ts=max(a.source_ts, b.source_ts),
        received_at=max(a.received_at, b.received_at), evaluated_at=eval_at,
        parent_ids=parent_ids, derivation_version="10m-from-2x5m-v1",
    ).validated()
    return DerivedCandleResult(
        candle=candle, status="READY" if volume_compatible else "PARTIAL",
        reason_code=None if volume_compatible else "volume_semantics_unverified",
        gap_start=None, gap_end=None,
    )
