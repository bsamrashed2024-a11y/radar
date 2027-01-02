"""اختبارات الوحدة 2 — 52 اختبارًا.

المجموعات:
A (10) نجاح أساسي
B (21) فشل/حدود
C (7)  إضافية
D (6)  اختبارات التصحيحات
E (3)  اختبارات نهائية
F (4)  تشديد التحقق + NULL ticker
G (1)  ترحيل حالة المصدر access_denied
الإجمالي = 52
"""
import sqlite3
import threading
from pathlib import Path
import json
from datetime import datetime, timezone, timedelta
from uuid import uuid4

import pytest

from radar.db.connection import open_connection, transaction
from radar.db.migrations import reset_and_apply, apply_migrations
from radar.db.tables import TABLES, EXPECTED_TABLE_COUNT
from radar.db.canonical import sha256_hex
from radar.db.audit_chain import append_audit, verify_audit_chain
from radar.db.retention import prune
from radar.db.repositories.coins_repo import CoinsRepo, CoinIdentifiersRepo
from radar.db.repositories.markets_repo import MarketsRepo, MarketPairsRepo
from radar.db.repositories.ohlcv_repo import OhlcvRepo
from radar.db.repositories.evidence_repo import (
    EvidenceRepo, EvidenceLinkRepo, verify_snapshot_hash,
)
from radar.db.repositories.signals_repo import SignalsRepo
from radar.db.repositories.alerts_repo import AlertsRepo
from radar.db.repositories.audit_repo import AuditRepo


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


@pytest.fixture
def db(tmp_path):
    p = tmp_path / "radar.db"
    reset_and_apply(str(p))
    conn = open_connection(str(p))
    yield conn
    conn.close()


def seed_coin(conn, cid=None, symbol="BTC"):
    cid = cid or str(uuid4())
    CoinsRepo(conn).insert(id=cid, symbol=symbol, name=symbol)
    return cid


def seed_exchange(conn, eid="binance"):
    conn.execute(
        "INSERT OR IGNORE INTO exchanges(id, ccxt_id, display_name, created_at) VALUES (?,?,?,?)",
        (eid, eid, eid.title(), now_iso()),
    )
    return eid


def seed_market(conn, ex="binance", base="BTC", quote="USDT"):
    eid = seed_exchange(conn, ex)
    b = seed_coin(conn, symbol=base)
    q = seed_coin(conn, symbol=quote)
    mid = str(uuid4())
    MarketsRepo(conn).insert(
        id=mid, exchange_id=eid, base_coin_id=b, quote_coin_id=q,
        symbol=f"{base}/{quote}", market_type="spot",
    )
    return mid, b, q


def test_schema_table_count_includes_b01_observation_tables(db):
    rows = db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    names = {r["name"] for r in rows if not r["name"].startswith("sqlite_")}
    assert len(names) == EXPECTED_TABLE_COUNT == 83


def test_all_tables_created_by_name(db):
    rows = db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    names = {r["name"] for r in rows if not r["name"].startswith("sqlite_")}
    assert names == set(TABLES)


def test_foreign_keys_pragma_on(db):
    assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_insert_coin_and_market_valid(db):
    mid, b, q = seed_market(db)
    assert MarketsRepo(db).find_by_id(mid) is not None


def test_insert_ohlcv_valid(db):
    mid, *_ = seed_market(db)
    OhlcvRepo(db).insert(
        market_id=mid, timeframe="1h", ts_utc=now_iso(),
        open=100.0, high=110.0, low=95.0, close=105.0, volume=10.0,
    )
    assert len(OhlcvRepo(db).latest(mid, "1h")) == 1


def test_insert_evidence_with_links_valid(db):
    mid, *_ = seed_market(db)
    sig = str(uuid4())
    SignalsRepo(db).insert(
        id=sig, analysis_run_id=None, coin_id=None, market_id=mid,
        strategy_id=None, ts_utc=now_iso(), direction="long",
        score=80.0, confidence=0.7,
    )
    ev = str(uuid4())
    EvidenceRepo(db).insert(
        id=ev, kind="ticker", source="binance", observed_at=now_iso(),
        payload_json='{"last":100}',
    )
    EvidenceLinkRepo(db).create(
        evidence_id=ev, target_type="signal", target_id=sig,
    )
    n = db.execute(
        "SELECT COUNT(*) FROM evidence_links WHERE evidence_id=?", (ev,)
    ).fetchone()[0]
    assert n == 1


def test_audit_chain_valid_after_5_inserts(db):
    for i in range(5):
        append_audit(db, actor="system", action="test", entity="x", entity_id=str(i))
    ok, reason = verify_audit_chain(db)
    assert ok, reason


def test_migrations_apply_in_order(tmp_path):
    p = tmp_path / "m.db"
    applied = reset_and_apply(str(p))
    assert applied == [*range(1, 18)]
    conn = open_connection(str(p))
    rows = conn.execute(
        "SELECT version FROM schema_version ORDER BY version"
    ).fetchall()
    assert [r[0] for r in rows] == [*range(1, 18)]
    assert apply_migrations(conn) == []
    conn.close()



def test_migration_005_preserves_existing_source_status_rows():
    conn = sqlite3.connect(":memory:", isolation_level=None)
    schema_dir = Path(__file__).resolve().parents[1] / "radar" / "db" / "schema" / "sqlite"
    conn.execute(
        """CREATE TABLE schema_version (
             version INTEGER PRIMARY KEY,
             applied_at TEXT NOT NULL,
             description TEXT
           )"""
    )
    for version in range(1, 5):
        path = next(schema_dir.glob(f"{version:03d}_*.sql"))
        conn.executescript(path.read_text(encoding="utf-8"))
        conn.execute(
            "INSERT INTO schema_version(version, applied_at, description) VALUES (?,?,?)",
            (version, "2026-01-01T00:00:00Z", path.name),
        )
    conn.execute(
        """INSERT INTO market_source_status
           (source_id,status,last_success_at,last_error_at,last_error,checked_at)
           VALUES(?,?,?,?,?,?)""",
        ("existing_source", "degraded", "2026-01-01T00:00:00Z",
         "2026-01-02T00:00:00Z", "previous provider issue", "2026-01-02T00:00:00Z"),
    )
    assert apply_migrations(conn) == [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]
    preserved = conn.execute(
        """SELECT status,last_success_at,last_error_at,last_error,checked_at
           FROM market_source_status WHERE source_id='existing_source'"""
    ).fetchone()
    assert preserved == (
        "degraded", "2026-01-01T00:00:00Z", "2026-01-02T00:00:00Z",
        "previous provider issue", "2026-01-02T00:00:00Z",
    )
    conn.execute(
        """INSERT INTO market_source_status(source_id,status,checked_at)
           VALUES('forbidden_source','access_denied','2026-01-03T00:00:00Z')"""
    )
    assert conn.execute(
        "SELECT status FROM market_source_status WHERE source_id='forbidden_source'"
    ).fetchone()[0] == "access_denied"
    conn.close()

def test_prune_respects_retention(db):
    mid, *_ = seed_market(db)
    OhlcvRepo(db).insert(
        market_id=mid, timeframe="1m", ts_utc="2020-01-01T00:00:00.000Z",
        open=1.0, high=2.0, low=0.5, close=1.5, volume=1.0,
    )
    OhlcvRepo(db).insert(
        market_id=mid, timeframe="1m", ts_utc=now_iso(),
        open=1.0, high=2.0, low=0.5, close=1.5, volume=1.0,
    )
    report = prune(db, now_utc=now_iso())
    assert report["pruned"]["ohlcv_1m"] == 1
    assert len(OhlcvRepo(db).latest(mid, "1m", 10)) == 1


def test_repository_crud_via_base(db):
    cid = seed_coin(db)
    repo = CoinsRepo(db)
    assert repo.exists(cid) is True
    assert repo.find_by_id(cid) is not None
def test_reject_duplicate_coin_symbol_on_same_platform(db):
    cid1 = seed_coin(db, symbol="ABC")
    CoinIdentifiersRepo(db).insert(
        id=str(uuid4()), coin_id=cid1, source="binance",
        external_id="ABC", platform="spot", network="BSC",
    )
    cid2 = seed_coin(db, symbol="ABC")
    with pytest.raises(sqlite3.IntegrityError):
        CoinIdentifiersRepo(db).insert(
            id=str(uuid4()), coin_id=cid2, source="binance",
            external_id="ABC", platform="spot", network="BSC",
        )


def test_allow_same_symbol_different_coins(db):
    cid1 = seed_coin(db, symbol="ABC")
    cid2 = seed_coin(db, symbol="ABC")
    CoinIdentifiersRepo(db).insert(
        id=str(uuid4()), coin_id=cid1, source="binance",
        external_id="ABC", platform="spot", network="BSC",
    )
    CoinIdentifiersRepo(db).insert(
        id=str(uuid4()), coin_id=cid2, source="mexc",
        external_id="ABC", platform="spot", network="BSC",
    )


def test_reject_market_with_unknown_base_coin(db):
    seed_exchange(db)
    q = seed_coin(db, symbol="USDT")
    with pytest.raises(sqlite3.IntegrityError):
        MarketsRepo(db).insert(
            id=str(uuid4()), exchange_id="binance",
            base_coin_id="nope", quote_coin_id=q,
            symbol="XXX/USDT", market_type="spot",
        )


def test_reject_market_with_unknown_quote_coin(db):
    seed_exchange(db)
    b = seed_coin(db, symbol="BTC")
    with pytest.raises(sqlite3.IntegrityError):
        MarketsRepo(db).insert(
            id=str(uuid4()), exchange_id="binance",
            base_coin_id=b, quote_coin_id="nope",
            symbol="BTC/NOPE", market_type="spot",
        )


def test_reject_ohlcv_with_high_less_than_low(db):
    mid, *_ = seed_market(db)
    with pytest.raises(sqlite3.IntegrityError):
        OhlcvRepo(db).insert(
            market_id=mid, timeframe="1h", ts_utc=now_iso(),
            open=100.0, high=90.0, low=95.0, close=105.0, volume=1.0,
        )


def test_reject_ohlcv_open_above_high(db):
    mid, *_ = seed_market(db)
    with pytest.raises(sqlite3.IntegrityError):
        OhlcvRepo(db).insert(
            market_id=mid, timeframe="1h", ts_utc=now_iso(),
            open=120.0, high=110.0, low=95.0, close=105.0, volume=1.0,
        )


def test_reject_ohlcv_close_below_low(db):
    mid, *_ = seed_market(db)
    with pytest.raises(sqlite3.IntegrityError):
        OhlcvRepo(db).insert(
            market_id=mid, timeframe="1h", ts_utc=now_iso(),
            open=100.0, high=110.0, low=95.0, close=90.0, volume=1.0,
        )


def test_reject_negative_volume(db):
    mid, *_ = seed_market(db)
    with pytest.raises(sqlite3.IntegrityError):
        OhlcvRepo(db).insert(
            market_id=mid, timeframe="1h", ts_utc=now_iso(),
            open=100.0, high=110.0, low=95.0, close=105.0, volume=-1.0,
        )


def test_reject_signal_score_out_of_range(db):
    mid, *_ = seed_market(db)
    with pytest.raises(sqlite3.IntegrityError):
        SignalsRepo(db).insert(
            id=str(uuid4()), analysis_run_id=None, coin_id=None,
            market_id=mid, strategy_id=None, ts_utc=now_iso(),
            direction="long", score=101.0, confidence=0.5,
        )


def test_reject_signal_confidence_out_of_range(db):
    mid, *_ = seed_market(db)
    with pytest.raises(sqlite3.IntegrityError):
        SignalsRepo(db).insert(
            id=str(uuid4()), analysis_run_id=None, coin_id=None,
            market_id=mid, strategy_id=None, ts_utc=now_iso(),
            direction="long", score=50.0, confidence=1.1,
        )


def test_reject_non_boolean_flag(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            "INSERT INTO exchanges(id, ccxt_id, display_name, has_ws_public, created_at) VALUES (?,?,?,?,?)",
            ("bad", "bad", "Bad", 2, now_iso()),
        )


def test_reject_evidence_link_to_missing_target(db):
    ev = str(uuid4())
    EvidenceRepo(db).insert(
        id=ev, kind="news", source="rss", observed_at=now_iso(),
        payload_json="{}",
    )
    with pytest.raises(ValueError):
        EvidenceLinkRepo(db).create(
            evidence_id=ev, target_type="signal", target_id="nope",
        )


def test_reject_evidence_link_to_missing_evidence(db):
    mid, *_ = seed_market(db)
    sig = str(uuid4())
    SignalsRepo(db).insert(
        id=sig, analysis_run_id=None, coin_id=None, market_id=mid,
        strategy_id=None, ts_utc=now_iso(), direction="long",
        score=50.0, confidence=0.5,
    )
    with pytest.raises(ValueError):
        EvidenceLinkRepo(db).create(
            evidence_id="does-not-exist",
            target_type="signal", target_id=sig,
        )


def test_reject_update_audit_log(db):
    append_audit(db, actor="system", action="x", entity="y")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("UPDATE audit_log SET actor='hacker'")


def test_reject_delete_audit_log(db):
    append_audit(db, actor="system", action="x", entity="y")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("DELETE FROM audit_log")


def test_detect_broken_audit_chain(db):
    for i in range(3):
        append_audit(db, actor="system", action="x", entity=str(i))
    db.execute("DROP TRIGGER trg_audit_no_update")
    db.execute("UPDATE audit_log SET actor='tampered' WHERE actor='system'")
    ok, reason = verify_audit_chain(db)
    assert ok is False and "mismatch" in reason


def test_concurrent_audit_inserts_stay_chain_valid(db):
    db_file = db.execute("PRAGMA database_list").fetchone()["file"]
    errors = []

    def worker(n):
            try:
                c = open_connection(db_file)
                for i in range(n):
                    append_audit(c, actor=f"t{n}", action="x", entity="y",
                                max_retries=15)
                c.close()
            except Exception as e:
                errors.append(e)

    t1 = threading.Thread(target=worker, args=(5,))
    t2 = threading.Thread(target=worker, args=(5,))
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    assert not errors, f"errors={errors}"
    ok, reason = verify_audit_chain(db)
    assert ok, reason


def test_dedup_window_blocks_duplicate_alert(db):
    rule = str(uuid4())
    db.execute(
        "INSERT INTO alert_rules(id, rule_type, dedup_window_sec, created_at) VALUES (?,?,?,?)",
        (rule, "explosion", 60, now_iso()),
    )
    ar = AlertsRepo(db)
    ar.insert(id=str(uuid4()), rule_id=rule, coin_id=None, signal_id=None,
            ts_utc=now_iso(), alert_type="explosion", dedup_key="BTC:explosion")
    assert ar.was_recently_sent("BTC:explosion", 60, now_iso()) is True


def test_dedup_window_allows_after_window(db):
    rule = str(uuid4())
    db.execute(
        "INSERT INTO alert_rules(id, rule_type, dedup_window_sec, created_at) VALUES (?,?,?,?)",
        (rule, "explosion", 60, now_iso()),
    )
    ar = AlertsRepo(db)
    old = (datetime.now(timezone.utc) - timedelta(seconds=61)).strftime(
        "%Y-%m-%dT%H:%M:%S.000Z"
    )
    ar.insert(id=str(uuid4()), rule_id=rule, coin_id=None, signal_id=None,
            ts_utc=old, alert_type="explosion", dedup_key="ETH:explosion")
    assert ar.was_recently_sent("ETH:explosion", 60, now_iso()) is False


def test_prune_messages_keeps_evidence(db):
    ev = str(uuid4())
    EvidenceRepo(db).insert(
        id=ev, kind="ticker", source="binance", observed_at=now_iso(),
        payload_json='{"last":1}',
    )
    conv = str(uuid4())
    db.execute("INSERT INTO conversations(id, started_at) VALUES (?,?)",
            (conv, now_iso()))
    db.execute(
        "INSERT INTO messages(id, conversation_id, role, ts_utc, content) VALUES (?,?,?,?,?)",
        (str(uuid4()), conv, "user", "2020-01-01T00:00:00.000Z", "hi"),
    )
    report = prune(db, now_utc=now_iso())
    assert report["pruned"]["messages"] == 1
    assert EvidenceRepo(db).exists(ev) is True


def test_prune_tickers_fills_summary(db):
    mid, *_ = seed_market(db)
    db.execute(
        "INSERT INTO tickers(market_id, ts_utc, last, volume_24h) VALUES (?,?,?,?)",
        (mid, "2020-01-01T00:00:00.000Z", 100.0, 10.0),
    )
    report = prune(db, now_utc=now_iso())
    assert report["summarized"]["tickers_1h_summary"] == 1
    n = db.execute("SELECT COUNT(*) FROM tickers_1h_summary").fetchone()[0]
    assert n == 1


def test_reject_prune_with_future_now(db):
    future = (datetime.now(timezone.utc) + timedelta(days=1)).strftime(
        "%Y-%m-%dT%H:%M:%S.000Z"
    )
    with pytest.raises(ValueError):
        prune(db, now_utc=future)


def test_market_pairs_link_markets_correctly(db):
    mid, b, q = seed_market(db)
    pid = str(uuid4())
    MarketPairsRepo(db).insert(id=pid, base_coin_id=b, quote_coin_id=q,
                            canonical_name="BTC/USDT")
    MarketPairsRepo(db).link_market(pair_id=pid, market_id=mid)
    n = db.execute(
        "SELECT COUNT(*) FROM market_pair_links WHERE pair_id=? AND market_id=?",
        (pid, mid),
    ).fetchone()[0]
    assert n == 1


def test_analysis_snapshot_hash_valid(db):
    run_id = str(uuid4())
    db.execute(
        "INSERT INTO analysis_runs(id, run_type, ts_utc, status) VALUES (?,?,?,?)",
        (run_id, "coin_analysis", now_iso(), "done"),
    )
    ev = str(uuid4())
    EvidenceRepo(db).insert(id=ev, kind="ticker", source="binance",
                            observed_at=now_iso(), payload_json='{"last":1}')
    snapshot = {"evidence": [{"id": ev, "payload": {"last": 1}}]}
    snap_json = json.dumps(snapshot, sort_keys=True, ensure_ascii=False,
                        separators=(",", ":"))
    h = sha256_hex(snap_json)
    sid = str(uuid4())
    db.execute(
        """INSERT INTO analysis_evidence_snapshots
        (id, analysis_run_id, created_at, evidence_count, evidence_ids_json,
            snapshot_json, snapshot_hash)
        VALUES (?,?,?,?,?,?,?)""",
        (sid, run_id, now_iso(), 1, json.dumps([ev]), snap_json, h),
    )
    ok, reason = verify_snapshot_hash(db, sid)
    assert ok, reason


def test_audit_genesis_has_single_root(db):
    append_audit(db, actor="a", action="x", entity="1")
    append_audit(db, actor="b", action="y", entity="2")
    n = db.execute(
        "SELECT COUNT(*) FROM audit_log WHERE prev_hash='GENESIS'"
    ).fetchone()[0]
    assert n == 1


def test_reject_duplicate_coin_identifier(db):
    cid = seed_coin(db, symbol="DUPE")
    CoinIdentifiersRepo(db).insert(
        id=str(uuid4()), coin_id=cid, source="binance",
        external_id="DUPE", platform="spot", network="ETH",
    )
    with pytest.raises(sqlite3.IntegrityError):
        CoinIdentifiersRepo(db).insert(
            id=str(uuid4()), coin_id=cid, source="binance",
            external_id="DUPE", platform="spot", network="ETH",
        )


def test_wrapped_coin_flag(db):
    orig = seed_coin(db, symbol="BTC")
    wrapped_id = str(uuid4())
    CoinsRepo(db).insert(id=wrapped_id, symbol="WBTC", name="Wrapped BTC",
                        is_wrapped=1, wrapped_of_coin_id=orig)
    row = CoinsRepo(db).find_by_id(wrapped_id)
    assert row["is_wrapped"] == 1
    assert row["wrapped_of_coin_id"] == orig


def test_market_derivatives_fields(db):
    eid = seed_exchange(db, "binance")
    b = seed_coin(db, symbol="BTC")
    q = seed_coin(db, symbol="USDT")
    mid = str(uuid4())
    MarketsRepo(db).insert(
        id=mid, exchange_id=eid, base_coin_id=b, quote_coin_id=q,
        symbol="BTCUSDT_250627", market_type="futures",
        settle_coin_id=q, expiry_utc="2025-06-27T00:00:00.000Z",
        contract_type="dated", is_linear=1, is_inverse=0,
    )
    row = MarketsRepo(db).find_by_id(mid)
    assert row["contract_type"] == "dated"
    assert row["is_linear"] == 1
def test_audit_repo_has_no_update_delete_api(db):
    repo = AuditRepo(db)
    assert not hasattr(repo, "update")
    assert not hasattr(repo, "delete")


def test_detect_tampered_snapshot(db):
    run_id = str(uuid4())
    db.execute(
        "INSERT INTO analysis_runs(id, run_type, ts_utc, status) VALUES (?,?,?,?)",
        (run_id, "coin_analysis", now_iso(), "done"),
    )
    snap_json = '{"evidence":[]}'
    h = sha256_hex(snap_json)
    sid = str(uuid4())
    db.execute(
        """INSERT INTO analysis_evidence_snapshots
        (id, analysis_run_id, created_at, evidence_count, evidence_ids_json,
            snapshot_json, snapshot_hash)
        VALUES (?,?,?,?,?,?,?)""",
        (sid, run_id, now_iso(), 0, "[]", snap_json, h),
    )
    db.execute(
        "UPDATE analysis_evidence_snapshots SET snapshot_json=? WHERE id=?",
        ('{"evidence":["tampered"]}', sid),
    )
    ok, reason = verify_snapshot_hash(db, sid)
    assert ok is False and "mismatch" in reason


def test_coin_identifier_null_platform_normalized(db):
    cid = seed_coin(db, symbol="NULLTEST")
    CoinIdentifiersRepo(db).insert(
        id=str(uuid4()), coin_id=cid, source="coingecko",
        external_id="nulltest", platform=None, network=None,
    )
    with pytest.raises(sqlite3.IntegrityError):
        CoinIdentifiersRepo(db).insert(
            id=str(uuid4()), coin_id=cid, source="coingecko",
            external_id="nulltest", platform=None, network=None,
        )


def test_prune_aggregates_tickers_ohlc_correctly(db):
    mid, *_ = seed_market(db)
    db.executemany(
        "INSERT INTO tickers(market_id, ts_utc, last, volume_24h) VALUES (?,?,?,?)",
        [
            (mid, "2020-01-01T00:05:00.000Z", 100.0, 10.0),
            (mid, "2020-01-01T00:15:00.000Z", 120.0, 10.0),
            (mid, "2020-01-01T00:55:00.000Z",  90.0, 10.0),
        ],
    )
    prune(db, now_utc=now_iso())
    row = db.execute(
        "SELECT open, high, low, close FROM tickers_1h_summary WHERE market_id=?",
        (mid,),
    ).fetchone()
    assert row["open"] == 100.0
    assert row["high"] == 120.0
    assert row["low"] == 90.0
    assert row["close"] == 90.0


def test_prune_messages_with_links_preserves_evidence(db):
    ev = str(uuid4())
    EvidenceRepo(db).insert(
        id=ev, kind="ticker", source="binance",
        observed_at=now_iso(), payload_json='{"x":1}',
    )
    conv = str(uuid4())
    db.execute("INSERT INTO conversations(id, started_at) VALUES (?,?)",
            (conv, now_iso()))
    old_msg = str(uuid4())
    db.execute(
        "INSERT INTO messages(id, conversation_id, role, ts_utc, content) VALUES (?,?,?,?,?)",
        (old_msg, conv, "user", "2020-01-01T00:00:00.000Z", "old"),
    )
    db.execute(
        "INSERT INTO message_evidence_refs(message_id, evidence_id) VALUES (?,?)",
        (old_msg, ev),
    )
    report = prune(db, now_utc=now_iso())
    assert report["pruned"]["messages"] == 1
    assert db.execute(
        "SELECT COUNT(*) FROM messages WHERE id=?", (old_msg,)
    ).fetchone()[0] == 0
    assert db.execute(
        "SELECT COUNT(*) FROM message_evidence_refs WHERE message_id=?",
        (old_msg,),
    ).fetchone()[0] == 0
    assert EvidenceRepo(db).exists(ev) is True


def test_prune_aggregates_orderbook_cumulative(db):
    mid, *_ = seed_market(db)
    db.executemany(
        """INSERT INTO orderbook_snapshots
        (market_id, ts_utc, imbalance, bid_depth, ask_depth)
        VALUES (?,?,?,?,?)""",
        [
            (mid, "2020-01-01T00:10:00.000Z", 0.2, 100.0, 50.0),
            (mid, "2020-01-01T00:20:00.000Z", 0.4,  60.0, 80.0),
        ],
    )
    prune(db, now_utc=now_iso())
    row = db.execute(
        """SELECT avg_imbalance, avg_imbalance_sum, avg_imbalance_count,
                max_wall_size
        FROM orderbook_1h_summary WHERE market_id=?""",
        (mid,),
    ).fetchone()
    assert abs(row["avg_imbalance"] - 0.3) < 1e-9
    assert row["avg_imbalance_sum"] == pytest.approx(0.6)
    assert row["avg_imbalance_count"] == 2
    assert row["max_wall_size"] == 100.0

    db.executemany(
        """INSERT INTO orderbook_snapshots
        (market_id, ts_utc, imbalance, bid_depth, ask_depth)
        VALUES (?,?,?,?,?)""",
        [
            (mid, "2020-01-01T00:30:00.000Z", 0.5,  70.0, 90.0),
            (mid, "2020-01-01T00:40:00.000Z", 0.5, 200.0, 30.0),
        ],
    )
    prune(db, now_utc=now_iso())
    row2 = db.execute(
        """SELECT avg_imbalance, avg_imbalance_sum, avg_imbalance_count,
                max_wall_size
        FROM orderbook_1h_summary WHERE market_id=?""",
        (mid,),
    ).fetchone()
    assert abs(row2["avg_imbalance"] - 0.4) < 1e-9
    assert row2["avg_imbalance_sum"] == pytest.approx(1.6)
    assert row2["avg_imbalance_count"] == 4
    assert row2["max_wall_size"] == 200.0


def test_verify_snapshot_detects_count_mismatch(db):
    run_id = str(uuid4())
    db.execute(
        "INSERT INTO analysis_runs(id, run_type, ts_utc, status) VALUES (?,?,?,?)",
        (run_id, "coin_analysis", now_iso(), "done"),
    )
    snap_json = json.dumps({"evidence": [{"id": "e1"}, {"id": "e2"}]},
                        sort_keys=True, separators=(",", ":"))
    h = sha256_hex(snap_json)
    sid = str(uuid4())
    db.execute(
        """INSERT INTO analysis_evidence_snapshots
        (id, analysis_run_id, created_at, evidence_count, evidence_ids_json,
            snapshot_json, snapshot_hash)
        VALUES (?,?,?,?,?,?,?)""",
        (sid, run_id, now_iso(), 2, json.dumps(["e1", "e2"]), snap_json, h),
    )
    db.execute(
        "UPDATE analysis_evidence_snapshots SET evidence_count=5 WHERE id=?",
        (sid,),
    )
    ok, reason = verify_snapshot_hash(db, sid)
    assert ok is False and "evidence_count mismatch" in reason


def test_verify_snapshot_detects_id_mismatch_with_valid_hash(db):
    run_id = str(uuid4())
    db.execute(
        "INSERT INTO analysis_runs(id, run_type, ts_utc, status) VALUES (?,?,?,?)",
        (run_id, "coin_analysis", now_iso(), "done"),
    )
    snap_json = json.dumps({"evidence": [{"id": "e1"}]},
                        sort_keys=True, separators=(",", ":"))
    h = sha256_hex(snap_json)
    sid = str(uuid4())
    db.execute(
        """INSERT INTO analysis_evidence_snapshots
        (id, analysis_run_id, created_at, evidence_count, evidence_ids_json,
            snapshot_json, snapshot_hash)
        VALUES (?,?,?,?,?,?,?)""",
        (sid, run_id, now_iso(), 1, json.dumps(["e1", "e2"]), snap_json, h),
    )
    ok, reason = verify_snapshot_hash(db, sid)
    assert ok is False
    assert ("evidence_count mismatch" in reason
            or "missing evidence ids" in reason)


def test_prune_aggregates_tickers_late_data_correctly(db):
    mid, *_ = seed_market(db)

    db.executemany(
        "INSERT INTO tickers(market_id, ts_utc, last, volume_24h) VALUES (?,?,?,?)",
        [
            (mid, "2020-01-01T00:10:00.000Z", 100.0, 10.0),
            (mid, "2020-01-01T00:20:00.000Z", 110.0, 10.0),
        ],
    )
    prune(db, now_utc=now_iso())
    row = db.execute(
        """SELECT open, high, low, close, first_ts, last_ts
        FROM tickers_1h_summary WHERE market_id=?""",
        (mid,),
    ).fetchone()
    assert row["open"] == 100.0
    assert row["close"] == 110.0
    assert row["first_ts"] == "2020-01-01T00:10:00.000Z"
    assert row["last_ts"] == "2020-01-01T00:20:00.000Z"

    db.execute(
        "INSERT INTO tickers(market_id, ts_utc, last, volume_24h) VALUES (?,?,?,?)",
        (mid, "2020-01-01T00:05:00.000Z", 90.0, 10.0),
    )
    prune(db, now_utc=now_iso())
    row2 = db.execute(
        """SELECT open, high, low, close, first_ts, last_ts
        FROM tickers_1h_summary WHERE market_id=?""",
        (mid,),
    ).fetchone()
    assert row2["open"] == 90.0
    assert row2["first_ts"] == "2020-01-01T00:05:00.000Z"
    assert row2["close"] == 110.0
    assert row2["last_ts"] == "2020-01-01T00:20:00.000Z"
    assert row2["high"] == 110.0
    assert row2["low"] == 90.0

    db.execute(
        "INSERT INTO tickers(market_id, ts_utc, last, volume_24h) VALUES (?,?,?,?)",
        (mid, "2020-01-01T00:50:00.000Z", 130.0, 10.0),
    )
    prune(db, now_utc=now_iso())
    row3 = db.execute(
        """SELECT open, high, low, close, first_ts, last_ts
        FROM tickers_1h_summary WHERE market_id=?""",
        (mid,),
    ).fetchone()
    assert row3["open"] == 90.0
    assert row3["first_ts"] == "2020-01-01T00:05:00.000Z"
    assert row3["close"] == 130.0
    assert row3["last_ts"] == "2020-01-01T00:50:00.000Z"
    assert row3["high"] == 130.0
    assert row3["low"] == 90.0


def test_verify_snapshot_rejects_non_list_ids(db):
    run_id = str(uuid4())
    db.execute(
        "INSERT INTO analysis_runs(id, run_type, ts_utc, status) VALUES (?,?,?,?)",
        (run_id, "coin_analysis", now_iso(), "done"),
    )
    snap_json = json.dumps({"evidence": []}, sort_keys=True,
                        separators=(",", ":"))
    h = sha256_hex(snap_json)
    sid = str(uuid4())
    db.execute(
        """INSERT INTO analysis_evidence_snapshots
        (id, analysis_run_id, created_at, evidence_count, evidence_ids_json,
            snapshot_json, snapshot_hash)
        VALUES (?,?,?,?,?,?,?)""",
        (sid, run_id, now_iso(), 0, '{"not":"a list"}', snap_json, h),
    )
    ok, reason = verify_snapshot_hash(db, sid)
    assert ok is False
    assert "not a list" in reason


def test_verify_snapshot_rejects_duplicate_ids(db):
    run_id = str(uuid4())
    db.execute(
        "INSERT INTO analysis_runs(id, run_type, ts_utc, status) VALUES (?,?,?,?)",
        (run_id, "coin_analysis", now_iso(), "done"),
    )
    snap_json = json.dumps({"evidence": [{"id": "e1"}]},
                        sort_keys=True, separators=(",", ":"))
    h = sha256_hex(snap_json)
    sid = str(uuid4())
    db.execute(
        """INSERT INTO analysis_evidence_snapshots
        (id, analysis_run_id, created_at, evidence_count, evidence_ids_json,
            snapshot_json, snapshot_hash)
        VALUES (?,?,?,?,?,?,?)""",
        (sid, run_id, now_iso(), 2, '["e1","e1"]', snap_json, h),
    )
    ok, reason = verify_snapshot_hash(db, sid)
    assert ok is False
    assert "duplicates" in reason


def test_verify_snapshot_rejects_evidence_not_a_list(db):
    run_id = str(uuid4())
    db.execute(
        "INSERT INTO analysis_runs(id, run_type, ts_utc, status) VALUES (?,?,?,?)",
        (run_id, "coin_analysis", now_iso(), "done"),
    )
    snap_json = json.dumps({"evidence": "oops"}, sort_keys=True,
                        separators=(",", ":"))
    h = sha256_hex(snap_json)
    sid = str(uuid4())
    db.execute(
        """INSERT INTO analysis_evidence_snapshots
        (id, analysis_run_id, created_at, evidence_count, evidence_ids_json,
            snapshot_json, snapshot_hash)
        VALUES (?,?,?,?,?,?,?)""",
        (sid, run_id, now_iso(), 1, '["e1"]', snap_json, h),
    )
    ok, reason = verify_snapshot_hash(db, sid)
    assert ok is False
    assert "not a list" in reason


def test_prune_skips_null_ticker_price(db):
    mid, *_ = seed_market(db)
    db.executemany(
        "INSERT INTO tickers(market_id, ts_utc, last, volume_24h) VALUES (?,?,?,?)",
        [
            (mid, "2020-01-01T00:10:00.000Z", 100.0, 10.0),
            (mid, "2020-01-01T00:15:00.000Z", None,   10.0),
            (mid, "2020-01-01T00:20:00.000Z", 110.0, 10.0),
        ],
    )
    report = prune(db, now_utc=now_iso())
    assert report["skipped"]["tickers_null_price"] == 1
    assert report["pruned"]["tickers"] == 3
    assert report["summarized"]["tickers_1h_summary"] == 2
    row = db.execute(
        """SELECT open, high, low, close
        FROM tickers_1h_summary WHERE market_id=?""",
        (mid,),
    ).fetchone()
    assert row["open"] == 100.0
    assert row["high"] == 110.0
    assert row["low"] == 100.0
    assert row["close"] == 110.0


def test_migration_006_defaults_preexisting_external_quotes_to_adapter_required():
    conn = sqlite3.connect(":memory:", isolation_level=None)
    schema_dir = Path(__file__).resolve().parents[1] / "radar" / "db" / "schema" / "sqlite"
    conn.execute(
        """CREATE TABLE schema_version (
             version INTEGER PRIMARY KEY,
             applied_at TEXT NOT NULL,
             description TEXT
           )"""
    )
    for version in range(1, 6):
        path = next(schema_dir.glob(f"{version:03d}_*.sql"))
        conn.executescript(path.read_text(encoding="utf-8"))
        conn.execute(
            "INSERT INTO schema_version(version, applied_at, description) VALUES (?,?,?)",
            (version, "2026-01-01T00:00:00Z", path.name),
        )
    conn.execute(
        """INSERT INTO external_markets(id,market_type,name,created_at,updated_at)
           VALUES('metals','metals','Metals','2026-01-01T00:00:00Z','2026-01-01T00:00:00Z')"""
    )
    conn.execute(
        """INSERT INTO external_instruments
           (id,market_id,symbol,name,instrument_type,price_type,created_at,updated_at)
           VALUES('gold_spot','metals','XAUUSD','Gold spot','spot','price',
                  '2026-01-01T00:00:00Z','2026-01-01T00:00:00Z')"""
    )
    conn.execute(
        """INSERT INTO external_quotes
           (id,instrument_id,source_id,source_ts,received_at,price)
           VALUES('old_quote','gold_spot','metalcharts','2026-01-01T00:00:00Z',
                  '2026-01-01T00:00:02Z',2000.0)"""
    )
    assert apply_migrations(conn) == [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]
    row = conn.execute(
        "SELECT origin FROM external_quotes WHERE id='old_quote'"
    ).fetchone()
    assert row[0] == "ADAPTER_REQUIRED"
    conn.close()


def test_migration_010_adds_composite_observation_indexes_and_query_plans(db):
    expected = {
        "idx_orderbook_obs_market_source_time": ("orderbook_observations", ("market_id", "source_id", "as_of")),
        "idx_funding_obs_market_source_time": ("funding_observations", ("market_id", "source_id", "as_of")),
        "idx_oi_obs_market_source_time": ("open_interest_observations", ("market_id", "source_id", "as_of")),
        "idx_ls_obs_market_source_time": ("long_short_observations", ("market_id", "source_id", "as_of")),
        "idx_leverage_obs_market_source_time": ("leverage_observations", ("market_id", "source_id", "as_of")),
        "idx_liquidation_events_source_identity": ("liquidation_events", ("market_id", "source_id", "provider_event_id")),
    }
    for index_name, (table, columns) in expected.items():
        rows = db.execute(f"PRAGMA index_info({index_name})").fetchall()
        assert tuple(row["name"] for row in rows) == columns
        assert db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='index' AND name=?",
            (index_name,),
        ).fetchone() is not None

    query = (
        "SELECT observation_id FROM funding_observations "
        "WHERE market_id=? AND source_id=? AND as_of>=? ORDER BY as_of"
    )
    details = " ".join(
        str(row["detail"]) for row in db.execute(
            "EXPLAIN QUERY PLAN " + query,
            ("market", "source", "2026-01-01T00:00:00Z"),
        ).fetchall()
    )
    assert "idx_funding_obs_market_source_time" in details


def test_migration_010_is_idempotent_and_forward_only(tmp_path):
    p = tmp_path / "migration-010.db"
    reset_and_apply(str(p))
    conn = open_connection(str(p))
    assert apply_migrations(conn) == []
    versions = [row[0] for row in conn.execute(
        "SELECT version FROM schema_version ORDER BY version"
    ).fetchall()]
    assert versions == [*range(1, 18)]
    conn.close()
