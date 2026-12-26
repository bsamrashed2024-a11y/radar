import sqlite3
from uuid import uuid4

import pytest

from radar.db.migrations import reset_and_apply
from radar.db.connection import open_connection
from radar.b01.liquidity import normalize_book, BookSession, VenueBookProfile
from radar.b01.writer import B01ObservationWriter, B01WriteRejected


def _seed(conn, market_type="spot"):
    now = "2026-12-27T00:00:00.000Z"
    conn.execute("INSERT INTO exchanges(id,ccxt_id,display_name,created_at) VALUES('binance','binance','Binance',?)", (now,))
    conn.execute("INSERT INTO data_sources(id,name,kind) VALUES('binance','Binance exchange','exchange')")
    conn.execute("INSERT INTO source_status(source_id,status,updated_at) VALUES('binance','ok',?)", (now,))
    conn.execute("INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('btc','BTC','Bitcoin',?,?)", (now,now))
    conn.execute("INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('usdt','USDT','Tether',?,?)", (now,now))
    conn.execute("""INSERT INTO markets(id,exchange_id,base_coin_id,quote_coin_id,symbol,market_type,created_at)
                    VALUES('market-1','binance','btc','usdt','BTC/USDT',?,?)""", (market_type,now))


@pytest.fixture
def writer_db(tmp_path):
    path = tmp_path / "writer.db"
    reset_and_apply(str(path))
    conn = open_connection(path)
    _seed(conn)
    yield conn
    conn.close()


def test_orderbook_writer_persists_exact_decimal_levels(writer_db):
    writer = B01ObservationWriter(writer_db)
    profile = VenueBookProfile("test-v1", lambda old, new: int(new) == int(old) + 1,
        lambda snap, diff: int(diff) >= int(snap), lambda book, checksum: checksum == "ok")
    session = BookSession("market-1", "binance", "epoch-a", profile)
    session.accept_snapshot("101", [("100.0000000001", "2.0000000003")],
                            [("101.0000000001", "3.0000000004")], checksum="ok")
    obs_id = writer.write_orderbook(
        market_id="market-1", source_id="binance", connection_epoch="epoch-a",
        sequence_id="101", session=session, source_ts=None,
        received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z",
        profile_version="fixture-v1", contract_version="b01-v1",
    )
    row = writer_db.execute(
        "SELECT top_bid_price,top_ask_price,integrity_status FROM orderbook_observations WHERE observation_id=?",
        (obs_id,),
    ).fetchone()
    assert row["top_bid_price"] == "100.0000000001"
    assert row["top_ask_price"] == "101.0000000001"
    assert row["integrity_status"] == "SYNCED"
    assert writer_db.execute(
        "SELECT COUNT(*) FROM orderbook_observation_levels WHERE observation_id=?", (obs_id,)
    ).fetchone()[0] == 2


def test_writer_rejects_fixture_origin(writer_db):
    writer = B01ObservationWriter(writer_db)
    profile = VenueBookProfile("test-v1", lambda old, new: int(new) == int(old) + 1,
        lambda snap, diff: int(diff) >= int(snap), lambda book, checksum: checksum == "ok")
    session = BookSession("market-1", "binance", "e", profile)
    session.accept_snapshot("1", [("100","1")], [("101","1")], checksum="ok")
    with pytest.raises(Exception, match="non_live_origin"):
        writer.write_orderbook(
            market_id="market-1", source_id="binance", connection_epoch="e",
            sequence_id="1", session=session, source_ts=None, received_at="r", as_of="a",
            profile_version="p1", contract_version="c1",
            origin="TEST_FIXTURE", data_state="TEST_FIXTURE",
        )


def test_writer_rejects_derivatives_data_in_spot_market(writer_db):
    from radar.b01.derivatives import FundingObservation
    writer = B01ObservationWriter(writer_db)
    with pytest.raises(B01WriteRejected, match="derivatives_market_required"):
        writer.write_funding(
            market_id="market-1", source_id="binance", connection_epoch="e", sequence_id="1",
            observation=FundingObservation.parse("0.001"), source_ts=None,
            received_at="r", as_of="a", profile_version="p1", contract_version="c1",
        )
