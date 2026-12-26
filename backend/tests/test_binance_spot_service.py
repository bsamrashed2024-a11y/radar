import asyncio

import pytest

from radar.db.migrations import reset_and_apply
from radar.db.connection import open_connection
from radar.b01.writer import B01ObservationWriter
from radar.b01.binance_spot_depth import BinanceDepthEvent
from radar.b01.binance_spot_service import BinanceSpotBookCollector


def _seed_spot_market(conn):
    now = "2026-12-27T00:00:00.000Z"
    conn.execute(
        "INSERT INTO exchanges(id,ccxt_id,display_name,created_at) VALUES('binance','binance','Binance',?)",
        (now,),
    )
    conn.execute("INSERT INTO data_sources(id,name,kind) VALUES('binance','Binance exchange','exchange')")
    conn.execute("INSERT INTO source_status(source_id,status,updated_at) VALUES('binance','ok',?)", (now,))
    conn.execute("INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('btc','BTC','Bitcoin',?,?)", (now,now))
    conn.execute("INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('usdt','USDT','Tether',?,?)", (now,now))
    conn.execute(
        """INSERT INTO markets(id,exchange_id,base_coin_id,quote_coin_id,symbol,market_type,created_at)
           VALUES('market-spot','binance','btc','usdt','BTC/USDT','spot',?)""",
        (now,),
    )


@pytest.fixture
def spot_db(tmp_path):
    path = tmp_path / "spot-collector.db"
    reset_and_apply(str(path))
    conn = open_connection(path)
    _seed_spot_market(conn)
    yield conn
    conn.close()


class FakeDepthAdapter:
    def __init__(self, events):
        self._events = events

    async def fetch_snapshot(self, symbol, *, limit, client=None):
        assert symbol == "BTC/USDT"
        assert limit == 100
        return {
            "lastUpdateId": 100,
            "bids": [["100", "1"]],
            "asks": [["101", "1"]],
        }

    async def events(self, symbol, stop, *, update_speed="100ms", connect=None):
        assert symbol == "BTC/USDT"
        for event in self._events:
            yield event
        stop.set()


def _event(first, final, bids=(), asks=(), event_time=1_700_000_000_000):
    return BinanceDepthEvent(
        symbol="BTCUSDT", first_update_id=first, final_update_id=final,
        event_time_ms=event_time, bids=tuple(bids), asks=tuple(asks),
    )


@pytest.mark.asyncio
async def test_spot_collector_buffers_snapshot_and_persists_contiguous_diffs(spot_db):
    events = [
        _event(99, 100),  # stale event is ignored
        _event(100, 101, bids=(("100", "2"),), event_time=1_700_000_000_100),
        _event(102, 103, bids=(("100", "0"), ("99", "1")),
               asks=(("101", "2"),), event_time=1_700_000_000_200),
    ]
    collector = BinanceSpotBookCollector(
        writer=B01ObservationWriter(spot_db),
        adapter=FakeDepthAdapter(events),
        clock=lambda: "2026-12-27T00:00:01Z",
        epoch_factory=lambda: "radar-epoch-spot",
    )
    stop = asyncio.Event()
    result = await collector.collect(
        stop=stop, market_id="market-spot", symbol="BTC/USDT",
        snapshot_limit=100, buffer_capacity=10,
    )

    assert result["status"] == "PARTIAL"
    assert result["written"] == 3  # one snapshot plus two contiguous diffs
    assert result["continuity"] == "CONTIGUOUS_UNTIL_STOP"
    assert result["data_state"] == "PARTIAL"
    rows = spot_db.execute(
        "SELECT observation_kind,sequence_id,integrity_status,checksum_status,data_state "
        "FROM orderbook_observations ORDER BY rowid"
    ).fetchall()
    assert [row["observation_kind"] for row in rows] == ["SNAPSHOT", "DIFF", "DIFF"]
    assert [row["sequence_id"] for row in rows] == ["100", "100:101", "102:103"]
    assert all(row["integrity_status"] == "SYNCED" for row in rows)
    assert all(row["checksum_status"] == "UNSUPPORTED" for row in rows)
    assert all(row["data_state"] == "PARTIAL" for row in rows)
    state = spot_db.execute(
        "SELECT connection_health,integrity_status,reason_code FROM orderbook_stream_state "
        "WHERE metric_id='orderbook'"
    ).fetchone()
    assert tuple(state) == ("DISCONNECTED", "STALE", "stop_requested")


@pytest.mark.asyncio
async def test_spot_collector_does_not_publish_snapshot_when_first_diff_has_gap(spot_db):
    collector = BinanceSpotBookCollector(
        writer=B01ObservationWriter(spot_db),
        adapter=FakeDepthAdapter([_event(103, 104)]),
        clock=lambda: "2026-12-27T00:00:01Z",
        epoch_factory=lambda: "radar-epoch-gap",
    )
    result = await collector.collect(
        stop=asyncio.Event(), market_id="market-spot", symbol="BTC/USDT",
        snapshot_limit=100, buffer_capacity=10,
    )
    assert result["status"] == "GAP_DETECTED"
    assert result["written"] == 0
    assert spot_db.execute("SELECT COUNT(*) FROM orderbook_observations").fetchone()[0] == 0
    state = spot_db.execute(
        "SELECT connection_health,integrity_status,reason_code FROM orderbook_stream_state "
        "WHERE metric_id='orderbook'"
    ).fetchone()
    assert tuple(state) == ("DISCONNECTED", "GAP_DETECTED", "snapshot_diff_boundary_gap")


@pytest.mark.asyncio
async def test_spot_collector_requires_explicit_bounded_buffer(spot_db):
    collector = BinanceSpotBookCollector(
        writer=B01ObservationWriter(spot_db),
        adapter=FakeDepthAdapter([]),
        clock=lambda: "2026-12-27T00:00:01Z",
        epoch_factory=lambda: "radar-epoch-invalid",
    )
    with pytest.raises(ValueError, match="positive_buffer_capacity_required"):
        await collector.collect(
            stop=asyncio.Event(), market_id="market-spot", symbol="BTC/USDT",
            snapshot_limit=100, buffer_capacity=0,
        )


@pytest.mark.asyncio
async def test_spot_collector_buffer_overflow_fails_closed_without_publishing(tmp_path):
    class OverflowAdapter(FakeDepthAdapter):
        async def fetch_snapshot(self, symbol, *, limit, client=None):
            await asyncio.sleep(0.02)
            return await super().fetch_snapshot(symbol, limit=limit, client=client)

    path = tmp_path / "overflow.db"
    reset_and_apply(str(path))
    conn = open_connection(path)
    _seed_spot_market(conn)
    try:
        collector = BinanceSpotBookCollector(
            writer=B01ObservationWriter(conn),
            adapter=OverflowAdapter([_event(100, 101), _event(102, 103)]),
            clock=lambda: "2026-12-27T00:00:01Z",
            epoch_factory=lambda: "radar-epoch-overflow",
        )
        result = await collector.collect(
            stop=asyncio.Event(), market_id="market-spot", symbol="BTC/USDT",
            snapshot_limit=100, buffer_capacity=1,
        )
        assert result["status"] == "GAP_DETECTED"
        assert result["reason"] == "diff_buffer_overflow"
        assert result["written"] == 0
        assert conn.execute("SELECT COUNT(*) FROM orderbook_observations").fetchone()[0] == 0
        state = conn.execute(
            "SELECT connection_health,integrity_status,reason_code FROM orderbook_stream_state "
            "WHERE metric_id='orderbook'"
        ).fetchone()
        assert tuple(state) == ("DISCONNECTED", "GAP_DETECTED", "diff_buffer_overflow")
    finally:
        conn.close()


@pytest.mark.asyncio
async def test_spot_collector_does_not_publish_snapshot_when_first_bridging_diff_is_invalid(spot_db):
    invalid_bridge = _event(100, 101, bids=(("101", "1"),))
    collector = BinanceSpotBookCollector(
        writer=B01ObservationWriter(spot_db),
        adapter=FakeDepthAdapter([invalid_bridge]),
        clock=lambda: "2026-12-27T00:00:01Z",
        epoch_factory=lambda: "radar-epoch-invalid-bridge",
    )
    result = await collector.collect(
        stop=asyncio.Event(), market_id="market-spot", symbol="BTC/USDT",
        snapshot_limit=100, buffer_capacity=10,
    )
    assert result["status"] == "GAP_DETECTED"
    assert result["written"] == 0
    assert spot_db.execute("SELECT COUNT(*) FROM orderbook_observations").fetchone()[0] == 0
