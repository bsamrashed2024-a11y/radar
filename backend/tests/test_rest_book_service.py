import pytest
from dataclasses import replace

from radar.db.connection import open_connection
from radar.db.migrations import reset_and_apply
from radar.b01.rest_orderbooks import normalize_rest_snapshot
from radar.b01.rest_book_service import MultiVenueRestBookCollector
from radar.b01.writer import B01ObservationWriter, B01WriteRejected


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
def rest_db(tmp_path):
    path = tmp_path / "rest-book.db"
    reset_and_apply(str(path))
    conn = open_connection(path)
    _seed_spot_market(conn)
    yield conn
    conn.close()


class FakeConnector:
    exchange_id = "binance"

    async def fetch_orderbook_snapshot(self, symbol, limit):
        return normalize_rest_snapshot(
            "binance",
            {"lastUpdateId": 123, "bids": [["100", "1"]], "asks": [["101", "2"]]},
            expected_symbol=symbol, depth_limit=limit,
        )


@pytest.mark.asyncio
async def test_rest_book_collector_persists_unverified_partial_snapshot_without_sequence(rest_db):
    collector = MultiVenueRestBookCollector(
        writer=B01ObservationWriter(rest_db),
        clock=lambda: "2026-12-27T00:00:01Z",
        epoch_factory=lambda: "radar-rest-epoch",
    )
    result = await collector.collect(
        connector=FakeConnector(), market_id="market-spot",
        symbol="BTC/USDT", depth_limit=20,
    )
    assert result["status"] == "PARTIAL"
    assert result["integrity_status"] == "UNVERIFIED"
    assert result["data_state"] == "PARTIAL"
    assert result["provider_snapshot_ref"] == "123"
    row = rest_db.execute(
        "SELECT provider_snapshot_ref,connection_epoch,integrity_status,checksum_status,"
        "depth_limit,data_state FROM orderbook_rest_observations"
    ).fetchone()
    assert tuple(row) == ("123", "radar-rest-epoch", "UNVERIFIED", "UNSUPPORTED", 20, "PARTIAL")
    levels = rest_db.execute(
        "SELECT side,price_decimal,quantity_decimal FROM orderbook_rest_observation_levels "
        "ORDER BY side"
    ).fetchall()
    assert len(levels) == 2
    state = rest_db.execute(
        "SELECT connection_health,integrity_status,last_sequence_id,reason_code "
        "FROM orderbook_stream_state WHERE metric_id='orderbook_rest'"
    ).fetchone()
    assert tuple(state) == ("CONNECTED", "UNVERIFIED", None, "rest_snapshot_no_continuity_proof")


def test_rest_snapshot_writer_rejects_live_or_synchronized_claims(rest_db):
    snapshot = normalize_rest_snapshot(
        "binance",
        {"lastUpdateId": 123, "bids": [["100", "1"]], "asks": [["101", "2"]]},
        expected_symbol="BTC/USDT", depth_limit=20,
    )
    writer = B01ObservationWriter(rest_db)
    common = dict(
        market_id="market-spot", source_id="binance", connection_epoch="epoch",
        snapshot=snapshot, received_at="2026-12-27T00:00:01Z",
        as_of="2026-12-27T00:00:01Z", contract_version="b01-v1",
    )
    with pytest.raises(B01WriteRejected, match="rest_snapshot_must_remain_partial"):
        writer.write_rest_snapshot(**common, data_state="LIVE")
    snapshot = replace(snapshot, integrity_status="SYNCED")
    with pytest.raises(B01WriteRejected, match="rest_snapshot_integrity_must_remain_unverified"):
        writer.write_rest_snapshot(**common)
