"""Forward migration 007 must preserve legacy records and primary keys."""
import sqlite3
from pathlib import Path

from radar.db.migrations import apply_migrations


def _legacy_database_with_rows():
    conn = sqlite3.connect(":memory:", isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    schema_dir = Path(__file__).resolve().parents[1] / "radar" / "db" / "schema" / "sqlite"
    conn.execute(
        """CREATE TABLE schema_version (
             version INTEGER PRIMARY KEY,
             applied_at TEXT NOT NULL,
             description TEXT
           )"""
    )
    for version in range(1, 7):
        path = next(schema_dir.glob(f"{version:03d}_*.sql"))
        conn.executescript(path.read_text(encoding="utf-8"))
        conn.execute(
            "INSERT INTO schema_version(version,applied_at,description) VALUES(?,?,?)",
            (version, "2026-12-01T00:00:00Z", path.name),
        )

    now = "2026-12-01T00:00:00Z"
    conn.execute(
        "INSERT INTO exchanges(id,ccxt_id,display_name,created_at) VALUES('binance','binance','Binance',?)",
        (now,),
    )
    conn.execute(
        "INSERT INTO data_sources(id,name,kind) VALUES('binance','Binance exchange','exchange')"
    )
    conn.execute(
        "INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('btc','BTC','Bitcoin',?,?)",
        (now, now),
    )
    conn.execute(
        "INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('usdt','USDT','Tether',?,?)",
        (now, now),
    )
    conn.execute(
        """INSERT INTO markets(id,exchange_id,base_coin_id,quote_coin_id,symbol,market_type,created_at)
           VALUES('market-1','binance','btc','usdt','BTC/USDT','spot',?)""",
        (now,),
    )
    conn.execute(
        """INSERT INTO orderbook_snapshots(
             market_id,ts_utc,bid_depth,ask_depth,imbalance,top_bid,top_ask,spread_pct)
           VALUES('market-1',?,10.0,11.0,-0.05,100.0,101.0,0.0099)""",
        (now,),
    )
    conn.execute(
        "INSERT INTO funding_rates(market_id,ts_utc,rate,next_funding_ts) VALUES('market-1',?,0.0001,NULL)",
        (now,),
    )
    conn.execute(
        "INSERT INTO open_interest(market_id,ts_utc,oi_contracts,oi_usd) VALUES('market-1',?,12.0,1200.0)",
        (now,),
    )
    conn.execute(
        """INSERT INTO long_short(market_id,ts_utc,long_pct,short_pct,ratio)
           VALUES('market-1',?,55.0,45.0,1.2222)""",
        (now,),
    )
    return conn, now


def _primary_key_columns(conn, table):
    return [
        row["name"]
        for row in sorted(
            (row for row in conn.execute(f"PRAGMA table_info({table})") if row["pk"]),
            key=lambda row: row["pk"],
        )
    ]


def test_migration_007_preserves_legacy_rows_and_primary_keys():
    conn, now = _legacy_database_with_rows()
    try:
        assert apply_migrations(conn) == [7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]
        assert _primary_key_columns(conn, "orderbook_snapshots") == ["market_id", "ts_utc"]
        assert _primary_key_columns(conn, "funding_rates") == ["market_id", "ts_utc"]
        assert _primary_key_columns(conn, "open_interest") == ["market_id", "ts_utc"]
        assert _primary_key_columns(conn, "long_short") == ["market_id", "ts_utc"]

        assert tuple(conn.execute(
            "SELECT bid_depth,ask_depth,top_bid,top_ask FROM orderbook_snapshots"
        ).fetchone()) == (10.0, 11.0, 100.0, 101.0)
        assert tuple(conn.execute(
            "SELECT rate FROM funding_rates"
        ).fetchone()) == (0.0001,)
        assert tuple(conn.execute(
            "SELECT oi_contracts,oi_usd FROM open_interest"
        ).fetchone()) == (12.0, 1200.0)
        assert tuple(conn.execute(
            "SELECT long_pct,short_pct,ratio FROM long_short"
        ).fetchone()) == (55.0, 45.0, 1.2222)

        # New provenance tables are additive; legacy records are not fabricated
        # into observations with invented source/epoch/sequence provenance.
        for table in (
            "orderbook_observations",
            "funding_observations",
            "open_interest_observations",
            "long_short_observations",
            "liquidation_events",
        ):
            assert conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0

        assert apply_migrations(conn) == []
        assert [row["version"] for row in conn.execute(
            "SELECT version FROM schema_version ORDER BY version"
        )] == [*range(1, 18)]
    finally:
        conn.close()
