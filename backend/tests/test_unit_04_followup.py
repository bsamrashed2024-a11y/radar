"""Additional regression tests for Unit 04 connector review.

These tests strengthen behavior assertions beyond constructor-only smoke tests.
"""
import asyncio
import pytest
import sqlite3

from radar.connectors.registry import EXCHANGES, Registry
from radar.connectors.health import HealthMonitor


def test_default_registry_registers_all_ten_connectors():
    registry = Registry()
    assert set(registry.list_registered()) == set(EXCHANGES)
    for exchange_id in EXCHANGES:
        connector = registry.create(exchange_id)
        assert connector.exchange_id == exchange_id


def test_health_monitor_persists_success_status():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE source_status (
            source_id TEXT PRIMARY KEY, last_success_at TEXT,
            last_error_at TEXT, last_error TEXT, status TEXT NOT NULL,
            latency_ms INTEGER, updated_at TEXT NOT NULL
        );
        CREATE TABLE data_quality (
            id TEXT PRIMARY KEY, source_id TEXT NOT NULL, ts_utc TEXT NOT NULL,
            metric TEXT NOT NULL, value REAL, notes TEXT
        );
    """)
    monitor = HealthMonitor(db)
    monitor.record_conn_test(source_id="binance", transport="rest", status="ok", latency_ms=42)
    row = db.execute("SELECT status, latency_ms FROM source_status WHERE source_id=?", ("binance",)).fetchone()
    assert row["status"] == "ok"
    assert row["latency_ms"] == 42
    quality = db.execute("SELECT metric, value FROM data_quality WHERE source_id=?", ("binance",)).fetchone()
    assert quality["metric"] == "conn_test"
    assert quality["value"] == 1.0
    db.close()

@pytest.mark.asyncio
async def test_ws_manager_really_reconnects_after_disconnect():
    from radar.connectors.ws_manager import WSManager

    attempts = {"count": 0}
    closed = {"count": 0}

    class Connection:
        def __init__(self, fail_first=False):
            self.fail_first = fail_first
            self.reads = 0

        async def recv(self):
            self.reads += 1
            if self.fail_first:
                raise ConnectionError("first connection dropped")
            if self.reads == 1:
                return '{"event":"ticker"}'
            raise ConnectionError("stop after proving reconnect")

    async def open_fn():
        attempts["count"] += 1
        if attempts["count"] == 1:
            return Connection(fail_first=True)
        return Connection()

    async def close_fn(conn):
        closed["count"] += 1

    manager = WSManager(
        exchange_id="binance",
        open_fn=open_fn,
        close_fn=close_fn,
        first_message_timeout=0.2,
        max_retries=1,
    )
    # Speed up retry in deterministic test; no external network is used.
    import radar.connectors.ws_manager as module
    original = module.WS_BACKOFF_BASE_SEC
    module.WS_BACKOFF_BASE_SEC = 0.001
    try:
        await manager._run_loop()
    finally:
        module.WS_BACKOFF_BASE_SEC = original

    assert attempts["count"] == 2
    assert manager.state.total_reconnects == 1
    assert closed["count"] >= 1


@pytest.mark.asyncio
async def test_ws_first_message_timeout_is_enforced():
    from radar.connectors.ws_manager import WSManager

    class SilentConnection:
        async def recv(self):
            await asyncio.sleep(1)

    async def open_fn():
        return SilentConnection()

    async def close_fn(conn):
        return None

    manager = WSManager(
        exchange_id="binance",
        open_fn=open_fn,
        close_fn=close_fn,
        first_message_timeout=0.01,
        max_retries=0,
    )
    await manager._run_loop()
    assert manager.state.connected is False
    assert "Timeout" in (manager.state.last_error or "")
