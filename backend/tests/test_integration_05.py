"""SQLite/buffer integration checks using only TEST_FIXTURE market data."""
import json
import sqlite3
import threading
from datetime import datetime, timezone

import pytest

from radar.connectors.connector_writer import ConnectorWriter
from radar.connectors.markets_writer import resolve_exchange_id
from radar.db.connection import open_connection
from radar.db.migrations import reset_and_apply
from radar.quality.repositories.data_quality_repo import DataQualityRepo
from radar.streams.buffer import BufferItem, MarketDataBuffer
from radar.streams.stream_engine import StreamEngine, WriteWorker
from radar.streams.volume_kind import (
    compute_top_20, load_volume_kind_status, verify_stored_volume_kind,
)


FIXTURE_SOURCE = "TEST_FIXTURE-exchange"
FIXTURE_MARKET = "TEST_FIXTURE-market"
FIXTURE_TS = "2026-01-02T03:04:05.000Z"


class FixtureOnlyGate:
    def validate_origin(self, origin, source_id, conn):
        if origin != "TEST_FIXTURE" or not source_id.startswith("TEST_FIXTURE-"):
            raise ValueError("fixture_gate_rejected_non_fixture_data")


def _setup_database(path):
    reset_and_apply(str(path))
    conn = open_connection(path)
    conn.execute(
        "INSERT INTO data_sources(id, name, kind) VALUES (?, ?, 'exchange')",
        (FIXTURE_SOURCE, FIXTURE_SOURCE),
    )
    conn.execute(
        "INSERT INTO exchanges(id, ccxt_id, display_name, created_at) VALUES (?, ?, ?, ?)",
        ("TEST_FIXTURE-exchange-id", "binance", "TEST_FIXTURE", FIXTURE_TS),
    )
    conn.execute(
        """INSERT INTO coins(id, symbol, name, is_wrapped, created_at, updated_at)
           VALUES ('TEST_FIXTURE-base', 'TEST', 'TEST_FIXTURE', 0, ?, ?)""",
        (FIXTURE_TS, FIXTURE_TS),
    )
    conn.execute(
        """INSERT INTO coins(id, symbol, name, is_wrapped, created_at, updated_at)
           VALUES ('TEST_FIXTURE-quote', 'USDT', 'TEST_FIXTURE', 0, ?, ?)""",
        (FIXTURE_TS, FIXTURE_TS),
    )
    conn.execute(
        """INSERT INTO markets
           (id, exchange_id, base_coin_id, quote_coin_id, symbol, market_type,
            active, created_at)
           VALUES (?, 'TEST_FIXTURE-exchange-id', 'TEST_FIXTURE-base',
                   'TEST_FIXTURE-quote', 'TEST/USDT', 'spot', 1, ?)""",
        (FIXTURE_MARKET, FIXTURE_TS),
    )
    conn.close()


def _fixture_writer(connection):
    return ConnectorWriter(connection, FixtureOnlyGate())


@pytest.mark.asyncio
async def test_worker_stores_ticker_and_raw_sample_atomically_on_one_sqlite_thread(tmp_path):
    db_path = tmp_path / "stream-fixture.db"
    _setup_database(db_path)
    # A successful DB write must not manufacture a healthy source status.
    setup_conn = open_connection(db_path)
    setup_conn.execute(
        """INSERT INTO source_status
           (source_id, status, updated_at)
           VALUES (?, 'degraded', ?)""",
        (FIXTURE_SOURCE, FIXTURE_TS),
    )
    setup_conn.close()
    owner_threads = []
    closed_threads = []

    class ThreadBoundConnection(sqlite3.Connection):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.owner_thread = threading.get_ident()
            owner_threads.append(self.owner_thread)

        def execute(self, *args, **kwargs):
            assert threading.get_ident() == self.owner_thread
            return super().execute(*args, **kwargs)

        def close(self):
            assert threading.get_ident() == self.owner_thread
            closed_threads.append(threading.get_ident())
            return super().close()

    def connection_factory(path):
        conn = sqlite3.connect(
            str(path), isolation_level=None, factory=ThreadBoundConnection,
        )
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    buffer = MarketDataBuffer()
    await buffer.put(BufferItem(
        data_type="ticker",
        payload={
            "ts_utc": FIXTURE_TS, "bid": 99.0, "ask": 101.0, "last": 100.0,
            "volume_24h": 2.5, "change_24h_pct": None, "source_ts": FIXTURE_TS,
        },
        source_id=FIXTURE_SOURCE, market_id=FIXTURE_MARKET,
        source_ts=FIXTURE_TS,
        raw_sample={"TEST_FIXTURE": True, "volume": "2.5"},
    ))
    worker = WriteWorker(
        buffer=buffer, db_path=db_path, connection_factory=connection_factory,
        writer_factory=_fixture_writer, origin="TEST_FIXTURE", state="PARTIAL",
    )
    worker.start()
    await buffer.join()
    await worker.stop()

    conn = open_connection(db_path)
    ticker_count = conn.execute("SELECT COUNT(*) FROM tickers").fetchone()[0]
    samples = conn.execute(
        "SELECT notes FROM data_quality WHERE metric='ticker_raw_sample'"
    ).fetchall()
    assert ticker_count == 1
    assert len(samples) == 1
    source_status = conn.execute(
        "SELECT status, last_success_at FROM source_status WHERE source_id=?",
        (FIXTURE_SOURCE,),
    ).fetchone()
    assert source_status["status"] == "degraded"
    assert source_status["last_success_at"] is None
    assert json.loads(samples[0]["notes"])["raw"]["TEST_FIXTURE"] is True
    assert len(owner_threads) == 1
    assert closed_threads == owner_threads
    conn.close()


@pytest.mark.asyncio
async def test_ticker_and_raw_sample_roll_back_together_on_sample_insert_failure(tmp_path):
    db_path = tmp_path / "stream-rollback-fixture.db"
    _setup_database(db_path)
    setup = open_connection(db_path)
    setup.execute("""
        CREATE TRIGGER TEST_FIXTURE_reject_raw_sample
        BEFORE INSERT ON data_quality
        WHEN NEW.metric = 'ticker_raw_sample'
        BEGIN SELECT RAISE(FAIL, 'TEST_FIXTURE sample failure'); END
    """)
    setup.close()

    buffer = MarketDataBuffer()
    await buffer.put(BufferItem(
        data_type="ticker",
        payload={"ts_utc": FIXTURE_TS, "last": 100.0},
        source_id=FIXTURE_SOURCE, market_id=FIXTURE_MARKET,
        raw_sample={"TEST_FIXTURE": True, "volume": "1"},
    ))
    worker = WriteWorker(
        buffer=buffer, db_path=db_path, writer_factory=_fixture_writer,
        origin="TEST_FIXTURE", state="PARTIAL", max_retries=0,
    )
    worker.start()
    await buffer.join()
    await worker.stop()

    conn = open_connection(db_path)
    assert conn.execute("SELECT COUNT(*) FROM tickers").fetchone()[0] == 0
    assert conn.execute(
        "SELECT COUNT(*) FROM data_quality WHERE metric='ticker_snapshot'"
    ).fetchone()[0] == 0
    assert len(buffer.dead_letters) == 1
    conn.close()


def test_internal_ticker_writer_does_not_manage_callers_transaction(tmp_path):
    db_path = tmp_path / "ticker-transaction-fixture.db"
    _setup_database(db_path)
    conn = open_connection(db_path)
    writer = _fixture_writer(conn)
    with pytest.raises(RuntimeError, match="requires_active_transaction"):
        writer.write_ticker_in_transaction(
            source_id=FIXTURE_SOURCE, origin="TEST_FIXTURE", state="PARTIAL",
            market_id=FIXTURE_MARKET,
            row={"ts_utc": FIXTURE_TS, "last": 100.0},
        )
    conn.execute("BEGIN IMMEDIATE")
    result = writer.write_ticker_in_transaction(
        source_id=FIXTURE_SOURCE, origin="TEST_FIXTURE", state="PARTIAL",
        market_id=FIXTURE_MARKET,
        row={"ts_utc": FIXTURE_TS, "last": 100.0},
    )
    assert result["status"] == "inserted"
    assert conn.in_transaction
    conn.execute("ROLLBACK")
    assert conn.execute("SELECT COUNT(*) FROM tickers").fetchone()[0] == 0
    conn.close()


def test_trade_writer_uses_idempotent_ids_and_exposes_stats(tmp_path):
    db_path = tmp_path / "trades-fixture.db"
    _setup_database(db_path)
    conn = open_connection(db_path)
    writer = _fixture_writer(conn)
    row = {
        "id": "TEST_FIXTURE-trade-id", "ts_utc": FIXTURE_TS,
        "price": 100.0, "size": 0.1, "side": "buy",
    }
    inserted = writer.write_trades(
        source_id=FIXTURE_SOURCE, origin="TEST_FIXTURE", state="PARTIAL",
        market_id=FIXTURE_MARKET, rows=[row, row],
    )
    assert inserted == 1
    assert writer.last_trade_stats == {
        "attempted": 2, "inserted": 1, "duplicates": 1,
    }
    no_id_row = {
        "ts_utc": "2026-01-02T03:04:06.000Z",
        "price": 100.0, "size": 0.2, "side": "sell",
    }
    assert writer.write_trades(
        source_id=FIXTURE_SOURCE, origin="TEST_FIXTURE", state="PARTIAL",
        market_id=FIXTURE_MARKET, rows=[no_id_row, no_id_row],
    ) == 1
    assert writer.last_trade_stats == {
        "attempted": 2, "inserted": 1, "duplicates": 1,
    }
    zero_id_row = {
        "id": 0, "ts_utc": "2026-01-02T03:04:07.000Z",
        "price": 100.0, "size": 0.4, "side": "buy",
    }
    assert writer.write_trades(
        source_id=FIXTURE_SOURCE, origin="TEST_FIXTURE", state="PARTIAL",
        market_id=FIXTURE_MARKET, rows=[zero_id_row],
    ) == 1
    assert conn.execute(
        "SELECT id FROM trades WHERE id='0'"
    ).fetchone()["id"] == "0"
    with pytest.raises(sqlite3.IntegrityError):
        writer.write_trades(
            source_id=FIXTURE_SOURCE, origin="TEST_FIXTURE", state="PARTIAL",
            market_id=FIXTURE_MARKET,
            rows=[
                {"id": "TEST_FIXTURE-rolled-back", "ts_utc": FIXTURE_TS,
                 "price": 100.0, "size": 0.3},
                {"id": "TEST_FIXTURE-invalid", "ts_utc": FIXTURE_TS,
                 "price": 100.0, "size": 0},
            ],
        )
    assert writer.last_trade_stats == {
        "attempted": 2, "inserted": 0, "duplicates": 0,
    }
    assert conn.execute(
        "SELECT COUNT(*) FROM trades WHERE id='TEST_FIXTURE-rolled-back'"
    ).fetchone()[0] == 0
    conn.close()


def test_exchange_resolution_prefers_ccxt_id_before_primary_id(tmp_path):
    db_path = tmp_path / "exchange-resolution-fixture.db"
    _setup_database(db_path)
    conn = open_connection(db_path)
    conn.execute(
        """INSERT INTO exchanges(id, ccxt_id, display_name, created_at)
           VALUES ('TEST_FIXTURE-id-match', 'TEST_FIXTURE-other', 'TEST_FIXTURE', ?)""",
        (FIXTURE_TS,),
    )
    conn.execute(
        """INSERT INTO exchanges(id, ccxt_id, display_name, created_at)
           VALUES ('binance', 'TEST_FIXTURE-alias', 'TEST_FIXTURE', ?)""",
        (FIXTURE_TS,),
    )
    assert resolve_exchange_id(conn, "binance") == "TEST_FIXTURE-exchange-id"
    assert resolve_exchange_id(conn, "TEST_FIXTURE-exchange-id") == "TEST_FIXTURE-exchange-id"
    assert resolve_exchange_id(conn, "") is None
    conn.close()


def test_latest_data_quality_record_breaks_timestamp_ties_by_rowid(tmp_path):
    db_path = tmp_path / "quality-fixture.db"
    _setup_database(db_path)
    conn = open_connection(db_path)
    repo = DataQualityRepo(conn)
    repo.write(
        source_id=FIXTURE_SOURCE, metric="TEST_FIXTURE_metric",
        value=1.0, notes="first", ts_utc=FIXTURE_TS,
    )
    repo.write(
        source_id=FIXTURE_SOURCE, metric="TEST_FIXTURE_metric",
        value=0.0, notes="last", ts_utc=FIXTURE_TS,
    )
    assert repo.latest(
        source_id=FIXTURE_SOURCE, metric="TEST_FIXTURE_metric",
    )["notes"] == "last"
    conn.close()


def _insert_test_ticker_sample(conn, *, source_ts=FIXTURE_TS, volume="2.5"):
    conn.execute(
        """INSERT INTO tickers
           (market_id, ts_utc, last, volume_24h)
           VALUES (?, ?, 100.0, ?)""",
        (FIXTURE_MARKET, FIXTURE_TS, float(volume)),
    )
    DataQualityRepo(conn).write(
        source_id=FIXTURE_SOURCE, metric="ticker_snapshot", value=1.0,
        ts_utc=FIXTURE_TS,
        notes=json.dumps({
            "market_id": FIXTURE_MARKET, "source_ts": source_ts,
            "origin": "TEST_FIXTURE",
        }),
    )
    DataQualityRepo(conn).write(
        source_id=FIXTURE_SOURCE, metric="ticker_raw_sample", value=1.0,
        ts_utc=FIXTURE_TS,
        notes=json.dumps({
            "market_id": FIXTURE_MARKET, "source_ts": source_ts,
            "raw": {
                "MOCK": True, "volume": volume, "quoteVolume": "250",
                "lastPrice": "100", "bidPrice": "99", "askPrice": "101",
            },
        }),
    )


def test_volume_kind_verification_reads_same_persisted_raw_sample(tmp_path):
    db_path = tmp_path / "volume-evidence-fixture.db"
    _setup_database(db_path)
    conn = open_connection(db_path)
    _insert_test_ticker_sample(conn)
    result = verify_stored_volume_kind(
        conn, source_id=FIXTURE_SOURCE, ccxt_id="binance",
        symbol="TEST/USDT", market_id=FIXTURE_MARKET,
    )
    assert result["scope"] == "market"
    assert result["symbol"] == "TEST/USDT"
    assert result["verified"] is True
    assert result["conclusion"] == "matched_base_volume"
    assert load_volume_kind_status(conn)[("binance", "TEST/USDT")]["verified"]
    conn.close()


def test_volume_kind_evidence_is_not_applied_to_other_markets(tmp_path):
    db_path = tmp_path / "market-scope-fixture.db"
    _setup_database(db_path)
    conn = open_connection(db_path)
    _insert_test_ticker_sample(conn)
    verify_stored_volume_kind(
        conn, source_id=FIXTURE_SOURCE, ccxt_id="binance",
        symbol="TEST/USDT", market_id=FIXTURE_MARKET,
    )
    status = load_volume_kind_status(conn)
    assert ("binance", "TEST/USDT") in status
    assert ("binance", "OTHER/USDT") not in status
    conn.close()


def test_top20_uses_saved_ticker_and_approximate_stable_quote(tmp_path):
    db_path = tmp_path / "top-markets-fixture.db"
    _setup_database(db_path)
    conn = open_connection(db_path)
    _insert_test_ticker_sample(conn)
    verify_stored_volume_kind(
        conn, source_id=FIXTURE_SOURCE, ccxt_id="binance",
        symbol="TEST/USDT", market_id=FIXTURE_MARKET,
    )
    result = compute_top_20(
        conn, now=datetime(2026, 1, 2, 3, 4, 6, tzinfo=timezone.utc),
    )
    assert [market["market_id"] for market in result["accepted_markets"]] == [FIXTURE_MARKET]
    assert result["accepted_markets"][0]["volume_usd_approx"] == pytest.approx(250.0)
    assert result["unique_coins"] == ["TEST_FIXTURE-base"]
    assert result["excluded_market_ids"] == []
    conn.close()


def test_top20_excludes_stale_ticker_and_records_market_id(tmp_path):
    db_path = tmp_path / "stale-market-fixture.db"
    _setup_database(db_path)
    conn = open_connection(db_path)
    _insert_test_ticker_sample(conn, source_ts="2025-01-01T00:00:00.000Z")
    verify_stored_volume_kind(
        conn, source_id=FIXTURE_SOURCE, ccxt_id="binance",
        symbol="TEST/USDT", market_id=FIXTURE_MARKET,
    )
    result = compute_top_20(
        conn, now=datetime(2026, 1, 2, 3, 4, 6, tzinfo=timezone.utc),
    )
    assert result["accepted_markets"] == []
    assert result["excluded_market_ids"] == [
        {"market_id": FIXTURE_MARKET, "reason": "stale"},
    ]
    conn.close()


@pytest.mark.parametrize(
    ("case", "expected_reason"),
    [
        ("invalid", "invalid_ticker"),
        ("zero", "zero_volume"),
        ("quote", "quote_conversion_unavailable"),
        ("missing", "ticker_missing"),
    ],
)
def test_top20_classifies_unusable_markets_and_keeps_excluded_ids(
    tmp_path, case, expected_reason,
):
    db_path = tmp_path / f"classification-{case}-fixture.db"
    _setup_database(db_path)
    conn = open_connection(db_path)
    if case != "missing":
        raw_volume = "-1" if case == "invalid" else ("0" if case == "zero" else "2.5")
        _insert_test_ticker_sample(conn, volume=raw_volume)
        verify_stored_volume_kind(
            conn, source_id=FIXTURE_SOURCE, ccxt_id="binance",
            symbol="TEST/USDT", market_id=FIXTURE_MARKET,
        )
    if case == "quote":
        conn.execute(
            "UPDATE coins SET symbol='ETH' WHERE id='TEST_FIXTURE-quote'"
        )
    result = compute_top_20(
        conn, now=datetime(2026, 1, 2, 3, 4, 6, tzinfo=timezone.utc),
    )
    assert result["accepted_markets"] == []
    assert result["excluded_market_ids"] == [
        {"market_id": FIXTURE_MARKET, "reason": expected_reason},
    ]
    conn.close()


@pytest.mark.asyncio
async def test_engine_start_does_not_claim_connected_without_a_subscription():
    class Connector:
        async def fetch_ticker_raw(self, symbol):
            raise AssertionError("TEST_FIXTURE no request should be made")

    engine = StreamEngine(connectors={"TEST_FIXTURE": Connector()})
    await engine.start()
    assert engine.health.get("TEST_FIXTURE").state.value == "disconnected"
    await engine.stop()


@pytest.mark.asyncio
async def test_engine_subscribes_only_to_an_exact_registered_market_symbol(tmp_path):
    db_path = tmp_path / "market-resolution-fixture.db"
    _setup_database(db_path)

    class Connector:
        async def fetch_ticker_raw(self, symbol):
            raise AssertionError("TEST_FIXTURE polling must not start")

    engine = StreamEngine(connectors={"binance": Connector()}, db_path=db_path)
    assert engine.worker is not None
    assert engine.worker.origin == "ADAPTER_REQUIRED"
    assert engine.worker.state == "PARTIAL"
    with pytest.raises(ValueError, match="symbol_not_resolved"):
        engine.subscribe("binance", "BTC/USDT", FIXTURE_MARKET)
    assert engine.subscribe("binance", "TEST/USDT", FIXTURE_MARKET)
    assert await engine.unsubscribe("binance", "TEST/USDT")
    await engine.stop()


@pytest.mark.asyncio
async def test_worker_persists_trade_and_ohlcv_fixture_items_without_loss(tmp_path):
    db_path = tmp_path / "market-events-fixture.db"
    _setup_database(db_path)
    buffer = MarketDataBuffer()
    await buffer.put(BufferItem(
        data_type="trade",
        payload={"id": "TEST_FIXTURE-trade", "ts_utc": FIXTURE_TS,
                 "price": 100.0, "size": 0.1, "side": "buy"},
        source_id=FIXTURE_SOURCE, market_id=FIXTURE_MARKET,
    ))
    await buffer.put(BufferItem(
        data_type="ohlcv",
        payload={"timeframe": "1m", "ts_utc": FIXTURE_TS, "open": 100.0,
                 "high": 101.0, "low": 99.0, "close": 100.5, "volume": 2.0},
        source_id=FIXTURE_SOURCE, market_id=FIXTURE_MARKET,
    ))
    worker = WriteWorker(
        buffer=buffer, db_path=db_path, writer_factory=_fixture_writer,
        origin="TEST_FIXTURE", state="PARTIAL",
    )
    worker.start()
    await buffer.join()
    await worker.stop()
    conn = open_connection(db_path)
    assert conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == 1
    assert conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0] == 1
    conn.close()


def test_write_worker_defaults_fail_closed_without_live_provenance(tmp_path):
    worker = WriteWorker(
        buffer=MarketDataBuffer(),
        db_path=tmp_path / "default-provenance.db",
    )
    try:
        assert worker.origin == "ADAPTER_REQUIRED"
        assert worker.state == "PARTIAL"
    finally:
        worker.executor.shutdown(wait=True)
