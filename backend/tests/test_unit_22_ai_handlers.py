from datetime import datetime, timezone
import sqlite3

import pytest

from radar.ai.context import (
    RadarAIContextError, ReadOnlyToolRegistry, ReadToolRequest,
)
from radar.ai.handlers import register_b01_market_snapshot_handler
from radar.b01.read_service import B01ReadRejected, B01ReadService


def test_b01_market_snapshot_handler_is_registered_and_fail_closed_when_empty():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    class RejectingService(B01ReadService):
        def latest_orderbook(self, *, market_id, source_id):
            raise B01ReadRejected("unknown_market")

    service = RejectingService(conn)
    registry = ReadOnlyToolRegistry()
    register_b01_market_snapshot_handler(registry, service)
    assert registry.registered_names == frozenset({"market.snapshot.read"})
    # Unknown market is rejected by B01's own domain boundary.
    with pytest.raises(RadarAIContextError, match="market_snapshot_read_rejected"):
        registry.invoke(ReadToolRequest(
            "market.snapshot.read", {"market_id": "unknown", "source_id": "exchange"}
        ))
    conn.close()


def test_handler_rejects_extra_or_missing_arguments():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    registry = ReadOnlyToolRegistry()
    register_b01_market_snapshot_handler(registry, B01ReadService(conn))
    for args in (
        {"market_id": "m1"},
        {"market_id": "m1", "source_id": "x", "unexpected": "value"},
    ):
        with pytest.raises(RadarAIContextError, match="market_snapshot_arguments_invalid"):
            registry.invoke(ReadToolRequest("market.snapshot.read", args))
    conn.close()


def test_handler_returns_explicit_unavailable_without_fabricating_market_data():
    class FakeService(B01ReadService):
        def latest_orderbook(self, *, market_id, source_id):
            return None

    conn = sqlite3.connect(":memory:")
    registry = ReadOnlyToolRegistry()
    register_b01_market_snapshot_handler(registry, FakeService(conn))
    result = registry.invoke(ReadToolRequest(
        "market.snapshot.read", {"market_id": "spot:BTC-USDT", "source_id": "binance"}
    ))
    assert result["status"] == "UNAVAILABLE"
    assert result["freshness"] == "UNASSESSED"
    assert result["production_eligible"] is False
    conn.close()


def test_handler_never_exposes_depth_when_integrity_is_not_verified():
    class FakeService(B01ReadService):
        def latest_orderbook(self, *, market_id, source_id):
            return {
                "observation_id": "ob-1", "as_of": "2027-01-01T00:00:00Z",
                "origin": "LIVE", "data_state": "LIVE",
                "integrity_status": "GAP", "connection_health": "DISCONNECTED",
                "checksum_status": "FAILED", "integrity_eligible": False,
                "levels_integrity_eligible": False,
                "levels": [{"side": "BID", "price_decimal": "1"}],
                "read_contract_version": "b01-read-v1",
            }

    conn = sqlite3.connect(":memory:")
    registry = ReadOnlyToolRegistry()
    register_b01_market_snapshot_handler(registry, FakeService(conn))
    result = registry.invoke(ReadToolRequest(
        "market.snapshot.read", {"market_id": "spot:BTC-USDT", "source_id": "binance"}
    ))
    assert result["status"] == "INTEGRITY_NOT_VERIFIED"
    assert result["levels"] == []
    assert result["freshness"] == "UNASSESSED"
    assert result["production_eligible"] is False
    conn.close()


def test_handler_exposes_verified_integrity_without_claiming_freshness():
    class FakeService(B01ReadService):
        def latest_orderbook(self, *, market_id, source_id):
            return {
                "observation_id": "ob-2", "as_of": "2027-01-01T00:00:00Z",
                "origin": "LIVE", "data_state": "LIVE",
                "integrity_status": "SYNCED", "connection_health": "CONNECTED",
                "checksum_status": "VERIFIED", "integrity_eligible": True,
                "levels_integrity_eligible": True,
                "levels": [{"side": "BID", "price_decimal": "1"}],
                "read_contract_version": "b01-read-v1",
            }

    conn = sqlite3.connect(":memory:")
    registry = ReadOnlyToolRegistry()
    register_b01_market_snapshot_handler(registry, FakeService(conn))
    result = registry.invoke(ReadToolRequest(
        "market.snapshot.read", {"market_id": "spot:BTC-USDT", "source_id": "binance"}
    ))
    assert result["status"] == "INTEGRITY_VERIFIED_FRESHNESS_UNASSESSED"
    assert result["levels"]
    assert result["freshness"] == "UNASSESSED"
    assert result["production_eligible"] is False
    conn.close()
