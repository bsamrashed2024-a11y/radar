from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from radar.analytics.timeframes import (
    CANONICAL_TIMEFRAMES, Candle, CandleValidationError,
    derive_10m, interval_bounds,
)

UTC = timezone.utc
BASE = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


def make_candle(*, candle_id, start, end, **overrides):
    values = dict(
        candle_id=candle_id, market_id="BTC-USDT", source_id="binance",
        market_type="SPOT", contract_id=None, quote_currency="USDT",
        timeframe="5m", start=start, end=end,
        open="100", high="105", low="99", close="103",
        volume="10", volume_unit="BTC", volume_semantics="BASE_ASSET",
        state="CLOSED", kind="NATIVE", origin="TEST_FIXTURE",
        data_state="TEST_FIXTURE", capability_status="UNTESTED",
        source_ts=start + timedelta(minutes=4), received_at=start + timedelta(minutes=4),
        evaluated_at=end,
    )
    values.update(overrides)
    return Candle(**values)


def test_canonical_registry_has_eleven_approved_periods():
    assert CANONICAL_TIMEFRAMES == (
        "1m", "5m", "15m", "30m", "1h", "4h", "6h", "12h", "1d", "1w", "1M"
    )


@pytest.mark.parametrize("tf,seconds", [
    ("1m", 60), ("5m", 300), ("10m", 600), ("15m", 900),
    ("30m", 1800), ("1h", 3600), ("4h", 14400), ("6h", 21600),
    ("12h", 43200), ("1d", 86400),
])
def test_fixed_timeframes_are_utc_aligned(tf, seconds):
    start, end = interval_bounds(BASE, tf)
    assert end - start == timedelta(seconds=seconds)
    assert start.tzinfo == UTC


def test_week_starts_monday_utc():
    start, end = interval_bounds("2026-01-08T18:00:00Z", "1w")
    assert start == datetime(2026, 1, 5, tzinfo=UTC)
    assert end == datetime(2026, 1, 12, tzinfo=UTC)


def test_month_is_calendar_aligned():
    start, end = interval_bounds("2026-02-14T12:00:00Z", "1M")
    assert start == datetime(2026, 2, 1, tzinfo=UTC)
    assert end == datetime(2026, 3, 1, tzinfo=UTC)


def test_naive_timestamp_is_rejected():
    with pytest.raises(CandleValidationError, match="timezone_aware"):
        interval_bounds(datetime(2026, 1, 1), "1h")


def test_unknown_timeframe_is_rejected():
    with pytest.raises(CandleValidationError, match="unknown_timeframe"):
        interval_bounds(BASE, "1y")


def test_native_candle_interval_must_match_registry_alignment():
    candle = make_candle(
        candle_id="misaligned", start=BASE + timedelta(minutes=1),
        end=BASE + timedelta(minutes=6),
    )
    with pytest.raises(CandleValidationError, match="alignment_invalid"):
        candle.validated()


def test_closed_candle_cannot_be_evaluated_before_interval_end():
    candle = make_candle(
        candle_id="premature-closed", start=BASE, end=BASE + timedelta(minutes=5),
        evaluated_at=BASE + timedelta(minutes=5) - timedelta(microseconds=1),
    )
    with pytest.raises(
        CandleValidationError, match="closed_candle_evaluated_before_interval_end"
    ):
        candle.validated()


def test_closed_candle_is_eligible_exactly_at_interval_end():
    candle = make_candle(
        candle_id="closed-at-boundary", start=BASE, end=BASE + timedelta(minutes=5),
        evaluated_at=BASE + timedelta(minutes=5),
    )
    assert candle.validated().state == "CLOSED"


def test_open_candle_remains_observable_before_interval_end():
    candle = make_candle(
        candle_id="open-before-boundary", start=BASE, end=BASE + timedelta(minutes=5),
        state="OPEN", evaluated_at=BASE + timedelta(minutes=2),
    )
    assert candle.validated().state == "OPEN"


def test_derive_10m_refuses_evaluation_before_bucket_close():
    first = make_candle(candle_id="p1", start=BASE, end=BASE + timedelta(minutes=5))
    second = make_candle(
        candle_id="p2", start=BASE + timedelta(minutes=5),
        end=BASE + timedelta(minutes=10), open="103", high="108",
        low="101", close="107", volume="12",
    )
    result = derive_10m(
        first, second,
        evaluated_at=BASE + timedelta(minutes=10) - timedelta(microseconds=1),
    )
    assert result.candle is None
    assert result.status == "GAP"
    assert result.reason_code == "derived_interval_evaluated_before_close"
    assert result.gap_start == BASE
    assert result.gap_end == BASE + timedelta(minutes=10)


def test_10m_cannot_be_mislabeled_as_native():
    candle = make_candle(
        candle_id="fake-native-10m", start=BASE, end=BASE + timedelta(minutes=10),
        timeframe="10m",
    )
    with pytest.raises(CandleValidationError, match="derived_timeframe_cannot_be_native"):
        candle.validated()


def test_derived_10m_requires_two_parent_ids_and_version():
    candle = make_candle(
        candle_id="incomplete-derived-10m", start=BASE, end=BASE + timedelta(minutes=10),
        timeframe="10m", kind="DERIVED", parent_ids=("parent-1",),
        derivation_version="10m-from-2x5m-v1",
    )
    with pytest.raises(CandleValidationError, match="derived_candle_lineage_incomplete"):
        candle.validated()


def test_native_candle_cannot_claim_derived_lineage():
    candle = make_candle(
        candle_id="native-with-parents", start=BASE, end=BASE + timedelta(minutes=5),
        parent_ids=("unexpected-parent",), derivation_version="unexpected-v1",
    )
    with pytest.raises(CandleValidationError, match="native_candle_cannot_have_derived_lineage"):
        candle.validated()


def test_derive_10m_uses_exact_two_closed_5m_parents():
    first = make_candle(candle_id="p1", start=BASE, end=BASE + timedelta(minutes=5))
    second = make_candle(
        candle_id="p2", start=BASE + timedelta(minutes=5),
        end=BASE + timedelta(minutes=10), open="103", high="108",
        low="101", close="107", volume="12",
    )
    result = derive_10m(first, second, evaluated_at=BASE + timedelta(minutes=10))
    assert result.status == "READY"
    assert result.candle is not None
    assert result.candle.open == Decimal("100")
    assert result.candle.high == Decimal("108")
    assert result.candle.low == Decimal("99")
    assert result.candle.close == Decimal("107")
    assert result.candle.volume == Decimal("22")
    assert result.candle.parent_ids == ("p1", "p2")
    assert result.candle.kind == "DERIVED"


def test_missing_parent_preserves_gap_without_candle():
    first = make_candle(candle_id="p1", start=BASE, end=BASE + timedelta(minutes=5))
    result = derive_10m(first, None, evaluated_at=BASE + timedelta(minutes=10))
    assert result.candle is None
    assert result.status == "GAP"
    assert result.reason_code == "5m_parent_missing"
    assert result.gap_start == BASE
    assert result.gap_end == BASE + timedelta(minutes=10)


def test_open_parent_is_not_aggregated():
    first = make_candle(candle_id="p1", start=BASE, end=BASE + timedelta(minutes=5), state="OPEN")
    second = make_candle(candle_id="p2", start=BASE + timedelta(minutes=5), end=BASE + timedelta(minutes=10))
    result = derive_10m(first, second, evaluated_at=BASE + timedelta(minutes=10))
    assert result.candle is None
    assert result.reason_code == "open_parent_not_eligible"


def test_incompatible_volume_semantics_keeps_volume_null():
    first = make_candle(candle_id="p1", start=BASE, end=BASE + timedelta(minutes=5))
    second = make_candle(
        candle_id="p2", start=BASE + timedelta(minutes=5),
        end=BASE + timedelta(minutes=10), volume_semantics="QUOTE_ASSET",
    )
    result = derive_10m(first, second, evaluated_at=BASE + timedelta(minutes=10))
    assert result.status == "PARTIAL"
    assert result.candle.volume is None
    assert result.reason_code == "volume_semantics_unverified"


def test_identity_mismatch_is_rejected():
    first = make_candle(candle_id="p1", start=BASE, end=BASE + timedelta(minutes=5))
    second = make_candle(
        candle_id="p2", start=BASE + timedelta(minutes=5),
        end=BASE + timedelta(minutes=10), market_id="ETH-USDT",
    )
    with pytest.raises(CandleValidationError, match="identity_mismatch"):
        derive_10m(first, second, evaluated_at=BASE + timedelta(minutes=10))


def test_invalid_parent_is_preserved_as_gap_not_aggregated():
    first = make_candle(
        candle_id="p1", start=BASE, end=BASE + timedelta(minutes=5), high="98"
    )
    second = make_candle(
        candle_id="p2", start=BASE + timedelta(minutes=5),
        end=BASE + timedelta(minutes=10),
    )
    result = derive_10m(first, second, evaluated_at=BASE + timedelta(minutes=10))
    assert result.candle is None
    assert result.status == "GAP"
    assert result.reason_code == "invalid_5m_parent:candle_ohlc_relationship_invalid"
    assert result.gap_start == BASE
    assert result.gap_end == BASE + timedelta(minutes=10)


def test_fixture_is_not_misreported_as_live():
    first = make_candle(candle_id="p1", start=BASE, end=BASE + timedelta(minutes=5))
    second = make_candle(candle_id="p2", start=BASE + timedelta(minutes=5), end=BASE + timedelta(minutes=10))
    result = derive_10m(first, second, evaluated_at=BASE + timedelta(minutes=10))
    assert result.candle.origin == "TEST_FIXTURE"
    assert result.candle.data_state == "TEST_FIXTURE"
