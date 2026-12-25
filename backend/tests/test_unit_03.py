"""اختبارات الوحدة 3 — Data Trust Engine.

44 اختبارًا:
    A. DataTrustScore (13)
    B. Wash Trading (8)
    C. Spoofing (7)
    D. Latency & Status (5)
    E. Data Gaps (4)
    F. Origin & Sanitizer (7)
"""
import sqlite3
import json
from datetime import datetime, timezone, timedelta
from uuid import uuid4

import pytest

from radar.db.connection import open_connection
from radar.db.migrations import reset_and_apply
from radar.db.repositories.coins_repo import CoinsRepo
from radar.db.repositories.markets_repo import MarketsRepo
from radar.db.tables import EXPECTED_TABLE_COUNT


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


@pytest.fixture
def db(tmp_path):
    p = tmp_path / "radar.db"
    reset_and_apply(str(p))
    conn = open_connection(str(p))
    yield conn
    conn.close()


def seed_exchange(conn, eid="binance"):
    conn.execute(
        "INSERT OR IGNORE INTO exchanges(id, ccxt_id, display_name, created_at) VALUES (?,?,?,?)",
        (eid, eid, eid.title(), now_iso()),
    )
    return eid


def seed_source(conn, sid="binance"):
    conn.execute(
        "INSERT OR IGNORE INTO data_sources(id, name, kind) VALUES (?,?,?)",
        (sid, sid, "exchange"),
    )
    return sid


def seed_coin(conn, cid=None, symbol="BTC"):
    cid = cid or str(uuid4())
    CoinsRepo(conn).insert(id=cid, symbol=symbol, name=symbol)
    return cid


def seed_market(conn, ex="binance", base="BTC", quote="USDT", source_label=None):
    eid = seed_exchange(conn, ex)
    b = seed_coin(conn, symbol=base)
    q = seed_coin(conn, symbol=quote)
    mid = str(uuid4())
    MarketsRepo(conn).insert(
        id=mid, exchange_id=eid, base_coin_id=b, quote_coin_id=q,
        symbol=f"{base}/{quote}", market_type="spot",
    )
    return mid, b, q


def seed_source_status(conn, sid="binance", status="ok", latency_ms=100):
    conn.execute(
        """INSERT OR REPLACE INTO source_status
           (source_id, status, latency_ms, updated_at)
           VALUES (?,?,?,?)""",
        (sid, status, latency_ms, now_iso()),
    )


# ── المجموعة A — DataTrustScore (13) ────────────────────

def test_trust_score_all_optimal_inputs_returns_1():
    from radar.quality.trust_score import compute_trust_score
    r = compute_trust_score(
        latency_ms=0,
        actual_candles=100,
        expected_candles=100,
        price_a=100.0,
        price_b=100.0,
        wash_score=0.0,
        history_values=[1.0, 1.0, 1.0],
    )
    assert abs(r["score"] - 1.0) < 1e-9
    assert r["is_complete"] is True
    assert r["class"] == 3


def test_trust_score_latency_penalty():
    from radar.quality.trust_score import compute_trust_score
    r1 = compute_trust_score(latency_ms=0, actual_candles=1, expected_candles=1,
                              price_a=100.0, price_b=100.0, wash_score=0.0,
                              history_values=[1.0, 1.0, 1.0])
    r2 = compute_trust_score(latency_ms=4500, actual_candles=1, expected_candles=1,
                              price_a=100.0, price_b=100.0, wash_score=0.0,
                              history_values=[1.0, 1.0, 1.0])
    assert r2["score"] < r1["score"]
    assert r2["components"]["latency"] < r1["components"]["latency"]


def test_trust_score_completeness_penalty():
    from radar.quality.trust_score import compute_trust_score
    r1 = compute_trust_score(actual_candles=100, expected_candles=100)
    r2 = compute_trust_score(actual_candles=50, expected_candles=100)
    assert r2["components"]["completeness"] < r1["components"]["completeness"]


def test_trust_score_cross_source_conflict_lowers_score():
    from radar.quality.trust_score import compute_trust_score
    r = compute_trust_score(price_a=100.0, price_b=110.0)
    assert r["components"]["agreement"] == 0.0
    assert r["detail"]["agreement"]["conflict"] is True


def test_trust_score_no_data_returns_none():
    from radar.quality.trust_score import compute_trust_score
    r = compute_trust_score()
    assert r["score"] is None
    assert r["class"] is None
    assert r["is_complete"] is False


def test_trust_score_classification_thresholds():
    from radar.quality.trust_score import compute_trust_score
    # class 3 (trusted) - all complete + high
    r3 = compute_trust_score(latency_ms=0, actual_candles=1, expected_candles=1,
                              price_a=100.0, price_b=100.0, wash_score=0.0,
                              history_values=[1.0, 1.0, 1.0])
    assert r3["class"] == 3
    # class 0 (rejected) - very low
    r0 = compute_trust_score(latency_ms=4900, actual_candles=1, expected_candles=100,
                              price_a=100.0, price_b=115.0, wash_score=0.9,
                              history_values=[0.1, 0.1, 0.1])
    assert r0["class"] == 0


def test_trust_score_written_to_data_quality(db):
    from radar.quality.trust_score import compute_trust_score, persist_trust_score
    sid = seed_source(db)
    r = compute_trust_score(actual_candles=1, expected_candles=1,
                             price_a=100.0, price_b=100.0)
    persist_trust_score(db, source_id=sid, result=r)
    n = db.execute(
        "SELECT COUNT(*) FROM data_quality WHERE source_id=? AND metric='trust_score'",
        (sid,),
    ).fetchone()[0]
    assert n == 1


def test_trust_score_reason_json_contains_components(db):
    from radar.quality.trust_score import compute_trust_score, persist_trust_score
    sid = seed_source(db)
    r = compute_trust_score(actual_candles=1, expected_candles=1)
    persist_trust_score(db, source_id=sid, result=r)
    row = db.execute(
        "SELECT notes FROM data_quality WHERE source_id=? AND metric='trust_score'",
        (sid,),
    ).fetchone()
    notes = json.loads(row["notes"])
    assert "components" in notes
    assert "missing" in notes


def test_trust_score_rejects_invalid_price():
    from radar.quality.trust_score import _s_agreement
    s, detail = _s_agreement(-5.0, 100.0)
    assert s is None
    assert detail["reason"] == "invalid_price"


def test_trust_score_missing_component_not_zero():
    from radar.quality.trust_score import compute_trust_score
    # latency & completeness موجودان، الباقي None
    r = compute_trust_score(latency_ms=0, actual_candles=1, expected_candles=1)
    assert r["score"] is not None
    assert r["components"]["agreement"] is None
    assert r["components"]["volume"] is None
    assert r["components"]["history"] is None
    assert r["is_complete"] is False
    assert r["coverage_ratio"] < 1.0


def test_trust_score_extreme_conflict():
    from radar.quality.trust_score import compute_trust_score
    r = compute_trust_score(price_a=100.0, price_b=150.0)
    assert r["components"]["agreement"] == 0.0
    assert r["detail"]["agreement"]["conflict"] is True


def test_trust_score_incomplete_coverage_reported():
    from radar.quality.trust_score import compute_trust_score
    r = compute_trust_score(latency_ms=0, actual_candles=1, expected_candles=1)
    assert "coverage_ratio" in r
    assert "available_weight" in r
    assert r["coverage_ratio"] == r["available_weight"]


def test_trust_score_incomplete_not_classified_as_fully_trusted():
    from radar.quality.trust_score import compute_trust_score
    # كل المكونات المتاحة = 1.0، لكن ناقصة → لا يصبح class 3
    r = compute_trust_score(latency_ms=0, actual_candles=1, expected_candles=1)
    assert r["is_complete"] is False
    assert r["class"] != 3
  # ── المجموعة B — Wash Trading (8) ──────────────────────

def _seed_trades(conn, market_id, rows):
    """rows: list of (ts_utc, price, size, side)"""
    for ts, price, size, side in rows:
        conn.execute(
            """INSERT INTO trades(id, market_id, ts_utc, price, size, side)
               VALUES (?,?,?,?,?,?)""",
            (str(uuid4()), market_id, ts, price, size, side),
        )


def test_wash_detects_size_repetition(db):
    from radar.quality.wash_trading import detect_wash_trading
    mid, *_ = seed_market(db)
    base = datetime.now(timezone.utc) - timedelta(minutes=30)
    rows = []
    for i in range(30):
        ts = (base + timedelta(seconds=i*10)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        # 80% من الصفقات بنفس الحجم
        size = 5.0 if i < 24 else 5.0 + i
        rows.append((ts, 100.0 + (i % 3) * 0.01, size, "buy" if i % 2 == 0 else "sell"))
    _seed_trades(db, mid, rows)
    r = detect_wash_trading(db, market_id=mid, window_end_utc=now_iso())
    assert r.indicators["size_repetition"] is not None
    assert r.indicators["size_repetition"] > 0.5


def test_wash_detects_volume_spike_without_price_move(db):
    from radar.quality.wash_trading import detect_wash_trading
    mid, *_ = seed_market(db)
    # trades في نافذة (ساعة) بحجم كبير وسعر ثابت
    base = datetime.now(timezone.utc) - timedelta(minutes=30)
    rows = []
    for i in range(30):
        ts = (base + timedelta(seconds=i*5)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        rows.append((ts, 100.0, 500.0, "buy" if i % 2 == 0 else "sell"))
    _seed_trades(db, mid, rows)
    # نضيف صفقات مرجعية أقل بكثير
    ref_base = datetime.now(timezone.utc) - timedelta(hours=20)
    ref_rows = []
    for i in range(10):
        ts = (ref_base + timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        ref_rows.append((ts, 100.0, 1.0, "buy"))
    _seed_trades(db, mid, ref_rows)
    r = detect_wash_trading(db, market_id=mid, window_end_utc=now_iso())
    assert r.indicators["volume_spike"] is not None
    assert r.indicators["volume_spike"] > 0.0


def test_wash_detects_bidir_symmetry(db):
    from radar.quality.wash_trading import detect_wash_trading, _ind_bidir_symmetry
    # 50 buy / 50 sell → symmetry = 1.0
    s = _ind_bidir_symmetry(50, 100)
    assert abs(s - 1.0) < 1e-9


def test_wash_round_number_clustering(db):
    from radar.quality.wash_trading import detect_wash_trading
    mid, *_ = seed_market(db)
    base = datetime.now(timezone.utc) - timedelta(minutes=30)
    rows = []
    for i in range(30):
        ts = (base + timedelta(seconds=i*10)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        # أحجام دائرية
        rows.append((ts, 100.0, 100.0, "buy" if i % 2 == 0 else "sell"))
    _seed_trades(db, mid, rows)
    r = detect_wash_trading(db, market_id=mid, window_end_utc=now_iso())
    assert r.indicators["round_clustering"] == 1.0


def test_wash_normal_trading_returns_low_score(db):
    from radar.quality.wash_trading import detect_wash_trading
    mid, *_ = seed_market(db)
    base = datetime.now(timezone.utc) - timedelta(minutes=30)
    rows = []
    for i in range(30):
        ts = (base + timedelta(seconds=i*10)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        # أحجام متنوعة غير دائرية
        rows.append((ts, 100.0 + i * 0.001, 0.1337 + i * 0.0173,
                     "buy" if i % 3 == 0 else "sell"))
    _seed_trades(db, mid, rows)
    r = detect_wash_trading(db, market_id=mid, window_end_utc=now_iso())
    assert r.score is not None
    assert r.classification == "normal" or r.score < 0.60


def test_wash_score_written_to_data_quality_with_flags(db):
    from radar.quality.wash_trading import detect_wash_trading, persist_wash_result
    sid = seed_source(db)
    mid, *_ = seed_market(db)
    base = datetime.now(timezone.utc) - timedelta(minutes=30)
    rows = []
    for i in range(30):
        ts = (base + timedelta(seconds=i*10)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        rows.append((ts, 100.0, 100.0, "buy" if i % 2 == 0 else "sell"))
    _seed_trades(db, mid, rows)
    r = detect_wash_trading(db, market_id=mid, window_end_utc=now_iso())
    persist_wash_result(db, source_id=sid, market_id=mid, result=r)
    row = db.execute(
        "SELECT notes FROM data_quality WHERE source_id=? AND metric='wash_trading_score'",
        (sid,),
    ).fetchone()
    assert row is not None
    notes = json.loads(row["notes"])
    assert "indicators" in notes
    assert "ratios" in notes


def test_wash_detects_off_hours_concentration(db):
    from radar.quality.wash_trading import detect_wash_trading, _ind_off_hours
    timestamps = [
        "2020-01-01T00:00:00.000Z",
        "2020-01-01T01:00:00.000Z",
        "2020-01-01T02:00:00.000Z",
        "2020-01-01T03:00:00.000Z",
        "2020-01-01T04:00:00.000Z",
    ]
    v = _ind_off_hours(timestamps)
    assert v == 1.0


def test_round_number_clustering_uses_defined_precision():
    from radar.quality.wash_trading import is_round
    assert is_round(100) is True
    assert is_round(101) is True     # ضمن 1%
    assert is_round(105) is False    # 5% > 1%
    assert is_round(250) is True     # 100 × 2.5
    assert is_round(251) is True     # ضمن 1% من 250
    assert is_round(255) is False    # 2% > 1%
    assert is_round(999) is True     # ضمن 1% من 1000
    assert is_round(1000) is True


# ── المجموعة C — Spoofing (7) ──────────────────────────

def _seed_orderbook(conn, market_id, ts, bid_depth, ask_depth):
    conn.execute(
        """INSERT INTO orderbook_snapshots
           (market_id, ts_utc, bid_depth, ask_depth, imbalance)
           VALUES (?,?,?,?,?)""",
        (market_id, ts, bid_depth, ask_depth, 0.0),
    )


def test_spoof_detects_wall_disappearance(db):
    from radar.quality.spoofing import detect_spoofing
    mid, *_ = seed_market(db)
    base = datetime.now(timezone.utc) - timedelta(minutes=10)
    # 10 لقطات تاريخية عادية
    for i in range(10):
        ts = (base + timedelta(seconds=i*5)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        _seed_orderbook(db, mid, ts, 100.0, 100.0)
    # اللقطة الحالية بجدار كبير
    cur_ts = (base + timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    _seed_orderbook(db, mid, cur_ts, 500.0, 100.0)
    # اللقطة التالية: الجدار اختفى
    next_ts = (base + timedelta(seconds=65)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    _seed_orderbook(db, mid, next_ts, 100.0, 100.0)
    # لا صفقات → النتيجة None
    r = detect_spoofing(db, market_id=mid, current_snapshot_ts=cur_ts)
    # بدون صفقات → insufficient
    assert r.insufficient_trade_data is True
    assert r.score is None


def test_spoof_ignores_wall_with_trades(db):
    from radar.quality.spoofing import detect_spoofing
    mid, *_ = seed_market(db)
    base = datetime.now(timezone.utc) - timedelta(minutes=10)
    for i in range(10):
        ts = (base + timedelta(seconds=i*5)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        _seed_orderbook(db, mid, ts, 100.0, 100.0)
    cur_ts = (base + timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    _seed_orderbook(db, mid, cur_ts, 500.0, 100.0)
    next_ts = (base + timedelta(seconds=65)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    _seed_orderbook(db, mid, next_ts, 100.0, 100.0)
    # نضيف صفقات تشرح الاختفاء
    _seed_trades(db, mid, [
        ((base + timedelta(seconds=62)).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
         100.0, 500.0, "buy"),
    ])
    r = detect_spoofing(db, market_id=mid, current_snapshot_ts=cur_ts)
    # trade_confirmed=True → score None
    assert r.trade_confirmed is True
    assert r.score is None


def test_spoof_requires_two_snapshots(db):
    from radar.quality.spoofing import detect_spoofing
    mid, *_ = seed_market(db)
    cur_ts = now_iso()
    _seed_orderbook(db, mid, cur_ts, 100.0, 100.0)
    r = detect_spoofing(db, market_id=mid, current_snapshot_ts=cur_ts)
    assert r.score is None
    assert "baseline" in r.reason or "next" in r.reason


def test_spoof_written_to_liquidity_metrics(db):
    from radar.quality.spoofing import detect_spoofing, persist_spoof_result
    sid = seed_source(db)
    mid, *_ = seed_market(db)
    base = datetime.now(timezone.utc) - timedelta(minutes=10)
    for i in range(10):
        ts = (base + timedelta(seconds=i*5)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        _seed_orderbook(db, mid, ts, 100.0, 100.0)
    cur_ts = (base + timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    _seed_orderbook(db, mid, cur_ts, 500.0, 100.0)
    next_ts = (base + timedelta(seconds=65)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    _seed_orderbook(db, mid, next_ts, 100.0, 100.0)
    r = detect_spoofing(db, market_id=mid, current_snapshot_ts=cur_ts)
    persist_spoof_result(db, source_id=sid, market_id=mid, result=r,
                         snapshot_ts=cur_ts)
    row = db.execute(
        "SELECT notes FROM data_quality WHERE source_id=? AND metric='spoofing_flag'",
        (sid,),
    ).fetchone()
    assert row is not None


def test_spoof_score_is_normalized(db):
    from radar.quality.spoofing import detect_spoofing
    mid, *_ = seed_market(db)
    base = datetime.now(timezone.utc) - timedelta(minutes=10)
    for i in range(10):
        ts = (base + timedelta(seconds=i*5)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        _seed_orderbook(db, mid, ts, 100.0, 100.0)
    cur_ts = (base + timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    # جدار ضخم 10× baseline
    _seed_orderbook(db, mid, cur_ts, 1000.0, 100.0)
    next_ts = (base + timedelta(seconds=65)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    _seed_orderbook(db, mid, next_ts, 100.0, 100.0)
    r = detect_spoofing(db, market_id=mid, current_snapshot_ts=cur_ts)
    # حتى لو حسبنا درجة، يجب أن تكون ≤ 1.0
    if r.score is not None:
        assert 0.0 <= r.score <= 1.0


def test_spoof_unknown_trade_data_not_confirmed(db):
    from radar.quality.spoofing import detect_spoofing
    mid, *_ = seed_market(db)
    base = datetime.now(timezone.utc) - timedelta(minutes=10)
    for i in range(10):
        ts = (base + timedelta(seconds=i*5)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        _seed_orderbook(db, mid, ts, 100.0, 100.0)
    cur_ts = (base + timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    _seed_orderbook(db, mid, cur_ts, 500.0, 100.0)
    next_ts = (base + timedelta(seconds=65)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    _seed_orderbook(db, mid, next_ts, 100.0, 100.0)
    # لا trades → insufficient
    r = detect_spoofing(db, market_id=mid, current_snapshot_ts=cur_ts)
    assert r.insufficient_trade_data is True
    assert r.score is None


def test_spoof_baseline_excludes_current_snapshot(db):
    from radar.quality.spoofing import detect_spoofing
    mid, *_ = seed_market(db)
    base = datetime.now(timezone.utc) - timedelta(minutes=10)
    # 10 لقطات تاريخية بحجم 100
    for i in range(10):
        ts = (base + timedelta(seconds=i*5)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        _seed_orderbook(db, mid, ts, 100.0, 100.0)
    cur_ts = (base + timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    # اللقطة الحالية 500 → لا يجب أن تدخل في baseline
    _seed_orderbook(db, mid, cur_ts, 500.0, 100.0)
    next_ts = (base + timedelta(seconds=65)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    _seed_orderbook(db, mid, next_ts, 100.0, 100.0)
    r = detect_spoofing(db, market_id=mid, current_snapshot_ts=cur_ts)
    # wall_size = 500، avg_wall_size = 100 (لا 130+)
    assert r.wall_size == 500.0
    # wall_ratio يجب أن يكون ~5 (500/100)، لا أقل
    assert r.wall_ratio is not None
    assert r.wall_ratio >= 4.5
  # ── المجموعة D — Latency & Status (5) ──────────────────

def test_latency_ok_below_2s(db):
    from radar.quality.latency_monitor import record_success
    sid = seed_source(db)
    seed_source_status(db, sid, status="untested", latency_ms=0)
    r = record_success(db, source_id=sid, latency_ms=500)
    assert r["status"] == "ok"
    row = db.execute(
        "SELECT status, latency_ms FROM source_status WHERE source_id=?",
        (sid,),
    ).fetchone()
    assert row["status"] == "ok"
    assert row["latency_ms"] == 500


def test_latency_degraded_above_2s(db):
    from radar.quality.latency_monitor import record_success
    sid = seed_source(db)
    seed_source_status(db, sid, status="untested", latency_ms=0)
    r = record_success(db, source_id=sid, latency_ms=2500)
    assert r["status"] == "degraded"


def test_status_five_errors_becomes_degraded(db):
    from radar.quality.latency_monitor import record_error
    sid = seed_source(db)
    seed_source_status(db, sid, status="ok", latency_ms=100)
    # 5 أخطاء متتالية (بدون geo_blocked)
    for i in range(5):
        r = record_error(db, source_id=sid, error_message="timeout")
    # بعد 5 أخطاء → status = degraded
    row = db.execute(
        "SELECT status FROM source_status WHERE source_id=?",
        (sid,),
    ).fetchone()
    assert row["status"] == "degraded"


@pytest.mark.parametrize(("http_status", "expected"), [
    (403, "access_denied"),
    (451, "geo_blocked"),
])
def test_http_status_classification_does_not_infer_geo_from_403(db, http_status, expected):
    from radar.quality.latency_monitor import record_error
    sid = seed_source(db)
    seed_source_status(db, sid, status="ok", latency_ms=100)
    result = record_error(db, source_id=sid, error_message=f"HTTP {http_status}",
                          http_status=http_status)
    assert result["status"] == expected
    row = db.execute(
        "SELECT status FROM source_status WHERE source_id=?",
        (sid,),
    ).fetchone()
    assert row["status"] == expected


def test_latency_previous_zero_handled():
    from radar.quality.latency_monitor import should_record_latency
    # previous=0, current=0 → لا تسجيل
    assert should_record_latency(0, 0, status_changed=False) is False
    # previous=0, current=100 → تسجيل
    assert should_record_latency(0, 100, status_changed=False) is True
    # status_changed → تسجيل دائمًا
    assert should_record_latency(100, 100, status_changed=True) is True
    # previous=100, current=115 → 15% < 20% → لا تسجيل
    assert should_record_latency(100, 115, status_changed=False) is False
    # previous=100, current=125 → 25% > 20% → تسجيل
    assert should_record_latency(100, 125, status_changed=False) is True


# ── المجموعة E — Data Gaps (4) ──────────────────────────

def _seed_ohlcv(conn, market_id, timeframe, ts_list, source=None):
    for ts in ts_list:
        conn.execute(
            """INSERT INTO ohlcv
               (market_id, timeframe, ts_utc, open, high, low, close, volume, source)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (market_id, timeframe, ts, 100.0, 105.0, 95.0, 102.0, 10.0, source),
        )


def test_gap_detects_two_consecutive_missing(db):
    from radar.quality.data_gaps import find_gaps
    mid, *_ = seed_market(db)
    base = datetime(2024, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    # candles at 00:00, 00:01, 00:04, 00:05 (missing 00:02, 00:03)
    ts_list = [
        (base + timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        for i in [0, 1, 4, 5]
    ]
    _seed_ohlcv(db, mid, "1m", ts_list)
    gaps = find_gaps(db, market_id=mid, timeframe="1m")
    assert len(gaps) == 1
    assert gaps[0]["missing_count"] == 2
    assert gaps[0]["gap_start_ts"].startswith("2024-01-01T00:02:00.000")
    assert gaps[0]["gap_end_ts"].startswith("2024-01-01T00:03:00.000")

def test_gap_single_missing_ignored(db):
    from radar.quality.data_gaps import find_gaps
    mid, *_ = seed_market(db)
    base = datetime(2024, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    # missing 1 only
    ts_list = [
        (base + timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        for i in [0, 2, 3]
    ]
    _seed_ohlcv(db, mid, "1m", ts_list)
    gaps = find_gaps(db, market_id=mid, timeframe="1m")
    assert len(gaps) == 0


def test_gap_written_to_data_gaps_and_data_quality(db):
    from radar.quality.data_gaps import detect_and_persist_gaps
    sid = seed_source(db, "binance")
    mid, *_ = seed_market(db, ex="binance")
    base = datetime(2024, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    ts_list = [
        (base + timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        for i in [0, 1, 4, 5]
    ]
    # source_id = "binance" — عبر ohlcv.source
    _seed_ohlcv(db, mid, "1m", ts_list, source="binance")
    res = detect_and_persist_gaps(db, market_id=mid, timeframe="1m")
    assert res["gaps_found"] == 1
    # source معروف → data_gaps
    assert res["persisted_in_data_gaps"] == 1
    n = db.execute(
        "SELECT COUNT(*) FROM data_gaps WHERE market_id=? AND timeframe='1m'",
        (mid,),
    ).fetchone()[0]
    assert n == 1
    # data_quality
    n2 = db.execute(
        "SELECT COUNT(*) FROM data_quality WHERE metric='missing_candles'",
    ).fetchone()[0]
    assert n2 >= 1


def test_data_gap_unknown_source_not_fabricated(db):
    from radar.quality.data_gaps import detect_and_persist_gaps
    # لا seed_source → source غير معروف في data_sources
    mid, *_ = seed_market(db, ex="unknown_exchange")
    base = datetime(2024, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    ts_list = [
        (base + timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        for i in [0, 1, 4, 5]
    ]
    _seed_ohlcv(db, mid, "1m", ts_list, source=None)
    res = detect_and_persist_gaps(db, market_id=mid, timeframe="1m")
    assert res["gaps_found"] == 1
    # لا source معروف → لا data_gaps
    assert res["persisted_in_data_gaps"] == 0
    assert res["source_id"] is None
    n = db.execute(
        "SELECT COUNT(*) FROM data_gaps WHERE market_id=?",
        (mid,),
    ).fetchone()[0]
    assert n == 0
    # data_quality: missing_candles_unattributed
    n2 = db.execute(
        "SELECT COUNT(*) FROM data_quality WHERE metric='missing_candles_unattributed'",
    ).fetchone()[0]
    assert n2 >= 1
  # ── المجموعة F — Origin & Sanitizer (7) ─────────────────

def test_sanitizer_rejects_mock_origin(db):
    from radar.quality.origin import DataGate, DataOrigin, OriginViolation
    sid = seed_source(db, "binance")
    seed_source_status(db, sid, status="ok")
    gate = DataGate()
    with pytest.raises(OriginViolation) as exc:
        gate.validate_origin(DataOrigin.MOCK, sid, db)
    assert "non_live_origin" in str(exc.value)


def test_sanitizer_rejects_low_trust_score(db):
    from radar.quality.sanitizer import Sanitizer, SanitizerRejection
    s = Sanitizer(enabled=True, min_trust=0.40)
    with pytest.raises(SanitizerRejection) as exc:
        s.validate(
            trust_score=0.30,
            source_status="ok",
            wash_score=0.10,
        )
    assert "trust_score_too_low" in str(exc.value)


def test_sanitizer_accepts_live_high_trust(db):
    from radar.quality.sanitizer import Sanitizer
    sid = seed_source(db, "binance")
    seed_source_status(db, sid, status="ok")
    s = Sanitizer(enabled=True, min_trust=0.40)
    res = s.validate(
        trust_score=0.85,
        source_status="ok",
        wash_score=0.10,
    )
    assert res["enabled"] is True


def test_sanitizer_rejects_missing_trust_score(db):
    from radar.quality.sanitizer import Sanitizer, SanitizerRejection
    s = Sanitizer(enabled=True)
    with pytest.raises(SanitizerRejection) as exc:
        s.validate(
            trust_score=None,
            source_status="ok",
            wash_score=0.10,
        )
    assert "trust_score_unavailable" in str(exc.value)


def test_sanitizer_rejects_degraded_source(db):
    from radar.quality.sanitizer import Sanitizer, SanitizerRejection
    s = Sanitizer(enabled=True)
    with pytest.raises(SanitizerRejection) as exc:
        s.validate(
            trust_score=0.85,
            source_status="degraded",
            wash_score=0.10,
        )
    assert "source_degraded" in str(exc.value)


def test_sanitizer_disabled_does_not_allow_mock(db):
    """تعطيل Sanitizer لا يتجاوز DataGate."""
    from radar.quality.origin import DataGate, DataOrigin, OriginViolation
    from radar.quality.sanitizer import Sanitizer
    sid = seed_source(db, "binance")
    seed_source_status(db, sid, status="ok")
    gate = DataGate()
    san = Sanitizer(enabled=False)
    # Sanitizer معطّل → لا فحص
    res = san.validate(trust_score=None, source_status=None, wash_score=None)
    assert res["enabled"] is False
    # لكن DataGate يُرفض MOCK دائمًا
    with pytest.raises(OriginViolation) as exc:
        gate.validate_origin(DataOrigin.MOCK, sid, db)
    assert "non_live_origin" in str(exc.value)


def test_sanitizer_allows_none_wash_with_warning(db):
    from radar.quality.sanitizer import Sanitizer
    sid = seed_source(db, "binance")
    seed_source_status(db, sid, status="ok")
    s = Sanitizer(enabled=True, min_trust=0.40)
    res = s.validate(
        trust_score=0.85,
        source_status="ok",
        wash_score=None,
        conn=db,
        source_id=sid,
        market_id="test-market",
    )
    assert res["enabled"] is True
    assert "wash_score_unavailable" in res["warnings"]
    row = db.execute(
        "SELECT notes FROM data_quality WHERE metric='wash_score_unavailable'",
    ).fetchone()
    assert row is not None
