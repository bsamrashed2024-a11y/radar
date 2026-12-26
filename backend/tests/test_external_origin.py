"""Focused tests for the independent external-market provenance gate."""
import sqlite3
from datetime import datetime, timezone

import pytest

from radar.db.migrations import apply_migrations
from radar.markets.instrument_registry import Instrument, InstrumentRegistry
from radar.markets.market_data_repo import MarketDataRepo
from radar.quality.external_origin import (
    ExternalDataGate,
    ExternalDataViolation,
    ExternalOrigin,
)


@pytest.fixture
def external_db():
    conn = sqlite3.connect(":memory:", isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    instrument = Instrument(
        id="test_gold", market_type="metals", symbol="XAUUSD", name="Gold spot",
        instrument_type="spot", price_type="price", source_id="metalcharts",
        source_symbol="XAU-USD-SPOT", quote_currency="USD", unit="USD/oz",
        coverage_status="PARTIAL", reliability=None,
    )
    MarketDataRepo(conn).sync_registry(InstrumentRegistry([instrument]))
    conn.execute(
        """INSERT INTO market_source_status(source_id,status,checked_at)
           VALUES('metalcharts','ok','2026-01-01T00:00:02.000Z')"""
    )
    yield conn
    conn.close()


def valid_args(**overrides):
    values = dict(
        instrument_id="test_gold",
        source_id="metalcharts",
        origin=ExternalOrigin.LIVE,
        source_ts="2026-01-01T00:00:00Z",
        received_at="2026-01-01T00:00:02Z",
        price=2000.0,
        max_age_seconds=30,
        now="2026-01-01T00:00:03Z",
        source_reliability=None,
        bid=1999.0,
        ask=2001.0,
    )
    values.update(overrides)
    return values


def test_external_gate_accepts_mapped_fresh_live_quote(external_db):
    result = ExternalDataGate().validate_quote(external_db, **valid_args())
    assert result["freshness"] == "FRESH"
    assert result["origin"] == "LIVE"
    assert result["data_age_seconds"] == 2
    assert result["current_age_seconds"] == 3
    assert result["source_reliability"] is None


@pytest.mark.parametrize("origin", ["MOCK", "TEST_FIXTURE", "ADAPTER_REQUIRED"])
def test_external_gate_rejects_non_live_origins(external_db, origin):
    with pytest.raises(ExternalDataViolation, match="external_non_live_origin"):
        ExternalDataGate().validate_quote(external_db, **valid_args(origin=origin))


def test_external_gate_rejects_unregistered_source_mapping(external_db):
    with pytest.raises(ExternalDataViolation, match="external_source_mapping_missing"):
        ExternalDataGate().validate_quote(external_db, **valid_args(source_id="unknown"))


def test_external_gate_rejects_missing_source_health(external_db):
    external_db.execute("DELETE FROM market_source_status WHERE source_id='metalcharts'")
    with pytest.raises(ExternalDataViolation, match="external_source_status_missing"):
        ExternalDataGate().validate_quote(external_db, **valid_args())


def test_external_gate_rejects_degraded_source(external_db):
    external_db.execute(
        "UPDATE market_source_status SET status='degraded' WHERE source_id='metalcharts'"
    )
    with pytest.raises(ExternalDataViolation, match="external_source_not_ok"):
        ExternalDataGate().validate_quote(external_db, **valid_args())


def test_external_gate_rejects_missing_freshness_contract(external_db):
    with pytest.raises(ExternalDataViolation, match="external_freshness_limit_missing"):
        ExternalDataGate().validate_quote(external_db, **valid_args(max_age_seconds=None))


def test_external_gate_rejects_stale_quote(external_db):
    external_db.execute(
        "UPDATE market_source_status SET checked_at='2026-01-01T00:01:00Z' WHERE source_id='metalcharts'"
    )
    with pytest.raises(ExternalDataViolation, match="external_quote_stale"):
        ExternalDataGate().validate_quote(
            external_db, **valid_args(now="2026-01-01T00:01:00Z")
        )


def test_external_gate_rejects_future_source_clock(external_db):
    with pytest.raises(ExternalDataViolation, match="external_source_clock_skew"):
        ExternalDataGate().validate_quote(
            external_db,
            **valid_args(source_ts="2026-01-01T00:00:10Z"),
        )


def test_external_gate_rejects_naive_timestamp(external_db):
    with pytest.raises(ExternalDataViolation, match="external_timestamp_invalid"):
        ExternalDataGate().validate_quote(
            external_db, **valid_args(source_ts="2026-01-01T00:00:00")
        )


@pytest.mark.parametrize("price", [0, -1, float("nan"), float("inf")])
def test_external_gate_rejects_invalid_price(external_db, price):
    with pytest.raises(ExternalDataViolation, match="external_quote_price_invalid"):
        ExternalDataGate().validate_quote(external_db, **valid_args(price=price))


@pytest.mark.parametrize("reliability", [-0.1, 1.1, float("nan")])
def test_external_gate_rejects_invalid_reliability(external_db, reliability):
    with pytest.raises(ExternalDataViolation, match="external_source_reliability_invalid"):
        ExternalDataGate().validate_quote(
            external_db, **valid_args(source_reliability=reliability)
        )


def test_external_gate_rejects_crossed_bid_ask(external_db):
    with pytest.raises(ExternalDataViolation, match="external_quote_crossed_market"):
        ExternalDataGate().validate_quote(
            external_db, **valid_args(bid=2002, ask=2001)
        )


def test_external_gate_rejects_inactive_instrument(external_db):
    external_db.execute(
        "UPDATE external_instruments SET is_active=0 WHERE id='test_gold'"
    )
    with pytest.raises(ExternalDataViolation, match="external_instrument_inactive"):
        ExternalDataGate().validate_quote(external_db, **valid_args())


def test_external_gate_does_not_change_crypto_datagate_contract():
    from radar.quality.origin import DataGate, DataOrigin, OriginViolation

    with pytest.raises(OriginViolation, match="missing_source_id"):
        # The legacy crypto DataGate remains independently callable and unchanged.
        DataGate().validate_origin(DataOrigin.LIVE, "", None)

def test_external_gate_rejects_stale_source_health(external_db):
    external_db.execute(
        "UPDATE market_source_status SET checked_at='2025-12-31T23:00:00Z' WHERE source_id='metalcharts'"
    )
    with pytest.raises(ExternalDataViolation, match="external_source_status_stale"):
        ExternalDataGate().validate_quote(external_db, **valid_args())
