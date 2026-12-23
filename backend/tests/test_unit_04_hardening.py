"""Regression tests for Unit 04 hardening.

These tests exercise real adapter methods with deterministic HTTP responses;
they never make network requests.
"""
import sqlite3
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from radar.connectors.registry import EXCHANGES
from radar.connectors.health import HealthMonitor
from radar.connectors.markets_writer import MarketsWriter, CoinIdentifierOutcome
from radar.db.connection import open_connection
from radar.db.migrations import reset_and_apply


class _Response:
    def __init__(self, status_code):
        self.status_code = status_code


class _AsyncClient:
    def __init__(self, status_code, *args, **kwargs):
        self.status_code = status_code

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def get(self, *args, **kwargs):
        return _Response(self.status_code)


def _connector_module(exchange_id):
    module_names = {
        "binance": "binance_connector", "bybit": "bybit_connector",
        "okx": "okx_connector", "coinbase": "coinbase_connector",
        "kraken": "kraken_connector", "kucoin": "kucoin_connector",
        "gateio": "gateio_connector", "bitget": "bitget_connector",
        "mexc": "mexc_connector", "htx": "htx_connector",
    }
    import importlib
    return importlib.import_module(f"radar.connectors.{module_names[exchange_id]}")


@pytest.mark.parametrize("exchange_id", EXCHANGES)
@pytest.mark.asyncio
async def test_http_403_is_not_assumed_to_be_geo_block(exchange_id):
    module = _connector_module(exchange_id)
    cls = next(value for value in vars(module).values()
               if isinstance(value, type) and getattr(value, "exchange_id", None) == exchange_id)
    with patch.object(module.httpx, "AsyncClient",
                      lambda *a, **kw: _AsyncClient(403)):
        result = await cls().test_rest()
    assert result.status == "partial"
    assert result.details.get("http_status") == 403


@pytest.mark.parametrize("exchange_id", EXCHANGES)
@pytest.mark.asyncio
async def test_http_451_is_classified_as_geo_restriction(exchange_id):
    module = _connector_module(exchange_id)
    cls = next(value for value in vars(module).values()
               if isinstance(value, type) and getattr(value, "exchange_id", None) == exchange_id)
    with patch.object(module.httpx, "AsyncClient",
                      lambda *a, **kw: _AsyncClient(451)):
        result = await cls().test_rest()
    assert result.status == "geo_blocked"
    assert result.details.get("http_status") == 451
    assert "451" in (result.error or "")


def test_health_monitor_persists_geo_restriction_evidence_for_451():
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
    HealthMonitor(db).record_conn_test(
        source_id="binance", transport="rest", status="geo_blocked",
        error="HTTP 451", details={"http_status": 451},
    )
    row = db.execute(
        "SELECT status FROM source_status WHERE source_id='binance'"
    ).fetchone()
    assert row["status"] == "geo_blocked"
    import json
    notes = json.loads(db.execute(
        "SELECT notes FROM data_quality WHERE metric='geo_restriction'"
    ).fetchone()["notes"])
    assert notes["http_status"] == 451
    assert notes["geo_reason"] == "confirmed"
    db.close()


def test_symbol_only_coin_identifier_remains_unlinked(tmp_path):
    db_path = tmp_path / "hardening.db"
    reset_and_apply(str(db_path))
    db = open_connection(str(db_path))
    now = "2026-01-01T00:00:00.000Z"
    db.execute(
        """INSERT INTO coins
           (id, symbol, name, is_wrapped, created_at, updated_at)
           VALUES ('coin-btc', 'BTC', 'Bitcoin', 0, ?, ?)""",
        (now, now),
    )
    ident_id, outcome = MarketsWriter(db).save_coin_identifier(
        exchange_id="kraken", symbol="BTC", external_id="XBT",
        platform="spot", network="",
    )
    row = db.execute(
        "SELECT coin_id FROM coin_identifiers WHERE id=?", (ident_id,)
    ).fetchone()
    assert outcome == CoinIdentifierOutcome.UNVERIFIED
    assert row["coin_id"] is None
    db.close()
