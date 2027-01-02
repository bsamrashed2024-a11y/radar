from datetime import datetime, timezone
import sqlite3

import pytest

from radar.ai.context import (
    RadarAIContextError, ReadOnlyToolRegistry, ReadToolRequest,
)
from radar.ai.handlers import register_alert_history_handler, register_b01_market_snapshot_handler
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


def test_source_status_handler_projects_safe_telemetry_without_live_claim():
    import sqlite3
    from radar.ai.context import ReadOnlyToolRegistry, ReadToolRequest
    from radar.ai.handlers import register_source_status_handler
    from radar.quality.repositories.source_status_repo import SourceStatusRepo

    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE source_status (
            source_id TEXT PRIMARY KEY, last_success_at TEXT, last_error_at TEXT,
            last_error TEXT, status TEXT, latency_ms INTEGER, updated_at TEXT
        )
    """)
    conn.execute(
        "INSERT INTO source_status VALUES (?,?,?,?,?,?,?)",
        ("exchange-x", "2027-01-01T10:00:00Z", None,
         "secret-bearing-provider-error", "ok", 42, "2027-01-01T10:00:01Z"),
    )
    registry = ReadOnlyToolRegistry()
    register_source_status_handler(registry, SourceStatusRepo(conn))
    result = registry.invoke(ReadToolRequest(
        "source.status.read", {"source_id": "exchange-x"}
    ))
    assert result["status"] == "ok"
    assert result["latency_ms"] == 42
    assert result["capability_status"] == "NOT_ASSESSED"
    assert result["freshness"] == "UNASSESSED"
    assert result["production_eligible"] is False
    assert "last_error" not in result
    assert "secret-bearing-provider-error" not in str(result)


def test_source_status_handler_returns_unavailable_for_unknown_source():
    import sqlite3
    from radar.ai.context import ReadOnlyToolRegistry, ReadToolRequest
    from radar.ai.handlers import register_source_status_handler
    from radar.quality.repositories.source_status_repo import SourceStatusRepo

    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE source_status (
            source_id TEXT PRIMARY KEY, last_success_at TEXT, last_error_at TEXT,
            last_error TEXT, status TEXT, latency_ms INTEGER, updated_at TEXT
        )
    """)
    registry = ReadOnlyToolRegistry()
    register_source_status_handler(registry, SourceStatusRepo(conn))
    result = registry.invoke(ReadToolRequest(
        "source.status.read", {"source_id": "missing-source"}
    ))
    assert result["status"] == "UNAVAILABLE"
    assert result["capability_status"] == "NOT_ASSESSED"
    assert result["production_eligible"] is False


def test_source_status_handler_rejects_extra_arguments():
    import sqlite3
    from radar.ai.context import RadarAIContextError, ReadOnlyToolRegistry, ReadToolRequest
    from radar.ai.handlers import register_source_status_handler
    from radar.quality.repositories.source_status_repo import SourceStatusRepo

    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE source_status (
            source_id TEXT PRIMARY KEY, last_success_at TEXT, last_error_at TEXT,
            last_error TEXT, status TEXT, latency_ms INTEGER, updated_at TEXT
        )
    """)
    registry = ReadOnlyToolRegistry()
    register_source_status_handler(registry, SourceStatusRepo(conn))
    with pytest.raises(RadarAIContextError, match="source_status_arguments_invalid"):
        registry.invoke(ReadToolRequest(
            "source.status.read", {"source_id": "exchange-x", "unexpected": "value"}
        ))


def test_alert_history_handler_reads_persisted_records_without_delivery_claim():
    from datetime import timedelta
    from radar.alerts.candidates import AlertCandidate, evaluate_alert
    from radar.alerts.read_service import AlertHistoryReadService
    from radar.ai.handlers import register_alert_history_handler
    from radar.alerts.store import persist_alert_decision
    from radar.db.migrations import apply_migrations

    base = datetime(2027, 1, 1, tzinfo=timezone.utc)
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    apply_migrations(conn)
    candidate = AlertCandidate(
        alert_type="INDICATOR_CROSS", instrument_id="BTC-USDT",
        rule_id="ema.cross", rule_version="1",
        evidence_ids=("ev-1",), source_ids=("source-a",),
        event_window_id="5m:2027-01-01T00:00Z",
        observed_at=base, received_at=base + timedelta(seconds=1),
        created_at=base + timedelta(seconds=2), expires_at=base + timedelta(minutes=5),
        origin="LIVE", data_state="LIVE", capability_status="SUPPORTED",
        freshness="FRESH", completeness="COMPLETE", units_verified=True,
    )
    decision = evaluate_alert(candidate)
    persist_alert_decision(conn, candidate, decision)
    before = conn.execute("SELECT COUNT(*) FROM alert_records").fetchone()[0]

    registry = ReadOnlyToolRegistry()
    register_alert_history_handler(registry, AlertHistoryReadService(conn))
    result = registry.invoke(ReadToolRequest(
        "alert.history.read", {"as_of": "2027-01-01T00:01:00Z"}
    ))
    after = conn.execute("SELECT COUNT(*) FROM alert_records").fetchone()[0]
    assert registry.registered_names == frozenset({"alert.history.read"})
    assert result["status"] == "AVAILABLE"
    assert result["record_count"] == 1
    assert result["records"][0]["instrument_id"] == "BTC-USDT"
    assert result["records"][0]["delivery_status"] == "NOT_ATTEMPTED"
    assert result["delivery_claim"] == "NONE"
    assert result["freshness"] == "AS_OF_QUERY_ONLY"
    assert result["production_eligible"] is False
    assert before == after == 1
    conn.close()


def test_alert_history_handler_filters_expired_and_suppressed_records():
    from datetime import timedelta
    from radar.alerts.candidates import AlertCandidate, evaluate_alert
    from radar.alerts.read_service import AlertHistoryReadService
    from radar.alerts.store import persist_alert_decision
    from radar.db.migrations import apply_migrations

    base = datetime(2027, 1, 1, tzinfo=timezone.utc)
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    apply_migrations(conn)
    candidate = AlertCandidate(
        alert_type="TEST", instrument_id="ETH-USDT", rule_id="test",
        rule_version="1", evidence_ids=("ev-test",), source_ids=("source-test",),
        event_window_id="1m:window", observed_at=base,
        received_at=base + timedelta(seconds=1), created_at=base + timedelta(seconds=2),
        expires_at=base + timedelta(minutes=1), origin="TEST_FIXTURE",
        data_state="TEST_FIXTURE", capability_status="NOT_ASSESSED",
        freshness="UNASSESSED", completeness="PARTIAL", units_verified=False,
    )
    persist_alert_decision(conn, candidate, evaluate_alert(candidate))
    registry = ReadOnlyToolRegistry()
    register_alert_history_handler(registry, AlertHistoryReadService(conn))
    args = {"as_of": "2027-01-01T00:00:30Z"}
    active = registry.invoke(ReadToolRequest("alert.history.read", args))
    all_records = registry.invoke(ReadToolRequest(
        "alert.history.read", {**args, "include_suppressed": True}
    ))
    expired = registry.invoke(ReadToolRequest(
        "alert.history.read", {"as_of": "2027-01-01T00:02:00Z", "include_suppressed": True}
    ))
    assert active["record_count"] == 0
    assert all_records["record_count"] == 1
    assert all_records["records"][0]["state"] == "SUPPRESSED"
    assert expired["record_count"] == 0
    conn.close()


def test_alert_history_handler_rejects_unsafe_arguments_and_naive_time():
    from radar.alerts.read_service import AlertHistoryReadService
    from radar.ai.handlers import register_alert_history_handler

    conn = sqlite3.connect(":memory:")
    registry = ReadOnlyToolRegistry()
    register_alert_history_handler(registry, AlertHistoryReadService(conn))
    for args in (
        {"as_of": "2027-01-01T00:00:00"},
        {"as_of": "not-a-time"},
        {"as_of": "2027-01-01T00:00:00Z", "sql": "SELECT 1"},
        {"as_of": "2027-01-01T00:00:00Z", "include_suppressed": "yes"},
    ):
        with pytest.raises(RadarAIContextError):
            registry.invoke(ReadToolRequest("alert.history.read", args))
    conn.close()



@pytest.mark.parametrize("tool_name", [
    "indicator.snapshot.read",
    "school.findings.read",
])
def test_unit22_unimplemented_analytics_read_tools_remain_fail_closed(tool_name):
    registry = ReadOnlyToolRegistry()
    # Policy allowlisting is not equivalent to a concrete, evidence-backed
    # handler. Until persisted/provenance-aware services exist, these tools
    # must remain unavailable rather than calculate from guessed inputs.
    with pytest.raises(RadarAIContextError, match="read_tool_handler_not_registered"):
        registry.invoke(ReadToolRequest(tool_name, {"market_id": "BTC-USDT"}))
    assert tool_name not in registry.registered_names


def test_unit22_handler_registry_rejects_write_capable_registration():
    registry = ReadOnlyToolRegistry()
    with pytest.raises(RadarAIContextError, match="handler_not_declared_read_only"):
        registry.register("indicator.snapshot.read", lambda _args: {"write": True}, read_only=False)
    assert registry.registered_names == frozenset()



def test_read_only_registry_composition_is_empty_and_fail_closed_by_default():
    from radar.ai.registry import build_read_only_registry

    registry = build_read_only_registry()
    assert registry.registered_names == frozenset()
    with pytest.raises(RadarAIContextError, match="read_tool_handler_not_registered"):
        registry.invoke(ReadToolRequest("market.snapshot.read", {
            "market_id": "spot:BTC-USDT", "source_id": "binance",
        }))


def test_read_only_registry_composes_only_explicitly_injected_services():
    from radar.ai.registry import build_read_only_registry

    conn = sqlite3.connect(":memory:")
    registry = build_read_only_registry(b01_service=B01ReadService(conn))
    assert registry.registered_names == frozenset({"market.snapshot.read"})
    with pytest.raises(RadarAIContextError, match="source_status_repository_required"):
        build_read_only_registry(source_status_repository=object())
    with pytest.raises(RadarAIContextError, match="ai_evidence_read_service_required"):
        build_read_only_registry(ai_evidence_read_service=object())
    conn.close()
