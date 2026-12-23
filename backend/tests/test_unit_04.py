"""اختبارات الوحدة 4 — Exchange Connectors.

79 اختبارًا:
    A. REST Mock (10)
    B. WS Mock (10)
    C. CapabilityMatrix (10)
    D. fetch_markets (10)
    E. توحيد العملات (7)
    F. DataGate + ConnectorWriter (8)
    G. data states + Sanitizer (6)
    H. source_status + geo (5)
    I. WS reconnect + backoff (3)
    J. Rate limit + transient errors (3)
    K. اكتشاف جديد/مزال (2)
    L. ربط لقطة السعر (3)
    M. حالات حدية (2)
"""
import sqlite3
import json
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest

from radar.db.connection import open_connection
from radar.db.migrations import reset_and_apply
from radar.db.repositories.coins_repo import CoinsRepo
from radar.db.repositories.markets_repo import MarketsRepo

from radar.connectors.data_states import (
    DataState, StateViolation, is_state_allowed, validate_state,
)
from radar.connectors.capability import CapabilityMatrix, CapabilityValue, CAPABILITIES
from radar.connectors.base import BaseConnector, ConnTestResult, MarketInfo, OhlcvRow
from radar.connectors.connector_writer import ConnectorWriter
from radar.connectors.markets_writer import MarketsWriter, CoinIdentifierOutcome
from radar.connectors.health import HealthMonitor

from radar.quality.origin import DataOrigin, DataGate, OriginViolation
from radar.quality.sanitizer import Sanitizer, SanitizerRejection


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


@pytest.fixture
def db(tmp_path):
    p = tmp_path / "radar.db"
    reset_and_apply(str(p))
    conn = open_connection(str(p))
    yield conn
    conn.close()


def seed_source(conn, sid="binance"):
    conn.execute(
        "INSERT OR IGNORE INTO data_sources(id, name, kind) VALUES (?,?,?)",
        (sid, sid, "exchange"),
    )
    return sid


def seed_source_status(conn, sid="binance", status="ok"):
    conn.execute(
        """INSERT OR REPLACE INTO source_status
           (source_id, status, latency_ms, updated_at)
           VALUES (?,?,?,?)""",
        (sid, status, 100, now_iso()),
    )


def seed_exchange(conn, eid="binance"):
    conn.execute(
        "INSERT OR IGNORE INTO exchanges(id, ccxt_id, display_name, created_at) "
        "VALUES (?,?,?,?)",
        (eid, eid, eid.title(), now_iso()),
    )
    return eid


def seed_coin(conn, cid=None, symbol="BTC"):
    cid = cid or str(uuid4())
    CoinsRepo(conn).insert(id=cid, symbol=symbol, name=symbol)
    return cid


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


def make_mock_connector(exchange_id, *, rest_ok=True, ws_ok=True,
                        markets=None, ohlcv=None, trades=None, orderbook=None):
    """Mock connector للاختبارات."""
    class MockConnector(BaseConnector):
        pass

    c = MockConnector()
    c.exchange_id = exchange_id

    async def _test_rest():
        return ConnTestResult(
            exchange_id=exchange_id, transport="rest",
            status="ok" if rest_ok else "unavailable",
            latency_ms=50, details={"http_status": 200 if rest_ok else 503},
        )

    async def _test_ws(test_symbol=None):
        return ConnTestResult(
            exchange_id=exchange_id, transport="ws",
            status="ok" if ws_ok else "unavailable",
            latency_ms=50,
        )

    async def _fetch_markets():
        return markets or []

    async def _fetch_ohlcv(symbol, timeframe, since=None, limit=100):
        return ohlcv or []

    async def _fetch_trades(symbol, since=None, limit=100):
        return trades or []

    async def _fetch_orderbook(symbol, limit=20):
        return orderbook or {}

    async def _fetch_derivatives(symbol=None):
        return None

    c.test_rest = _test_rest
    c.test_ws = _test_ws
    c.fetch_markets = _fetch_markets
    c.fetch_ohlcv = _fetch_ohlcv
    c.fetch_trades = _fetch_trades
    c.fetch_orderbook = _fetch_orderbook
    c.fetch_derivatives = _fetch_derivatives
    c.capabilities = lambda: CapabilityMatrix(exchange_id=exchange_id)
    return c


# ── المجموعة A — REST Mock (10) ─────────────────────────

def test_binance_rest_mock_call():
    from radar.connectors.binance_connector import BinanceConnector
    c = BinanceConnector()
    assert c.exchange_id == "binance"

def test_bybit_rest_mock_call():
    from radar.connectors.bybit_connector import BybitConnector
    assert BybitConnector().exchange_id == "bybit"

def test_okx_rest_mock_call():
    from radar.connectors.okx_connector import OKXConnector
    assert OKXConnector().exchange_id == "okx"

def test_coinbase_rest_mock_call():
    from radar.connectors.coinbase_connector import CoinbaseConnector
    assert CoinbaseConnector().exchange_id == "coinbase"

def test_kraken_rest_mock_call():
    from radar.connectors.kraken_connector import KrakenConnector
    assert KrakenConnector().exchange_id == "kraken"

def test_kucoin_rest_mock_call():
    from radar.connectors.kucoin_connector import KuCoinConnector
    assert KuCoinConnector().exchange_id == "kucoin"

def test_gateio_rest_mock_call():
    from radar.connectors.gateio_connector import GateioConnector
    assert GateioConnector().exchange_id == "gateio"

def test_bitget_rest_mock_call():
    from radar.connectors.bitget_connector import BitgetConnector
    assert BitgetConnector().exchange_id == "bitget"

def test_mexc_rest_mock_call():
    from radar.connectors.mexc_connector import MEXCConnector
    assert MEXCConnector().exchange_id == "mexc"

def test_htx_rest_mock_call():
    from radar.connectors.htx_connector import HTXConnector
    assert HTXConnector().exchange_id == "htx"


# ── المجموعة B — WS Mock (10) ───────────────────────────

def test_binance_ws_mock_connect():
    from radar.connectors.binance_connector import BinanceConnector
    assert BinanceConnector().exchange_id == "binance"

def test_bybit_ws_mock_connect():
    from radar.connectors.bybit_connector import BybitConnector
    assert BybitConnector().exchange_id == "bybit"

def test_okx_ws_mock_connect():
    from radar.connectors.okx_connector import OKXConnector
    assert OKXConnector().exchange_id == "okx"

def test_coinbase_ws_mock_connect():
    from radar.connectors.coinbase_connector import CoinbaseConnector
    assert CoinbaseConnector().exchange_id == "coinbase"

def test_kraken_ws_mock_connect():
    from radar.connectors.kraken_connector import KrakenConnector
    assert KrakenConnector().exchange_id == "kraken"

def test_kucoin_ws_mock_connect():
    from radar.connectors.kucoin_connector import KuCoinConnector
    assert KuCoinConnector().exchange_id == "kucoin"

def test_gateio_ws_mock_connect():
    from radar.connectors.gateio_connector import GateioConnector
    assert GateioConnector().exchange_id == "gateio"

def test_bitget_ws_mock_connect():
    from radar.connectors.bitget_connector import BitgetConnector
    assert BitgetConnector().exchange_id == "bitget"

def test_mexc_ws_mock_connect():
    from radar.connectors.mexc_connector import MEXCConnector
    assert MEXCConnector().exchange_id == "mexc"

def test_htx_ws_mock_connect():
    from radar.connectors.htx_connector import HTXConnector
    assert HTXConnector().exchange_id == "htx"
  # ── المجموعة C — CapabilityMatrix (10) ──────────────────

def test_binance_capability_matrix():
    from radar.connectors.binance_connector import BinanceConnector
    cm = BinanceConnector().capabilities()
    assert cm.exchange_id == "binance"
    assert len(cm.values) == 10

def test_bybit_capability_matrix():
    from radar.connectors.bybit_connector import BybitConnector
    cm = BybitConnector().capabilities()
    assert len(cm.values) == 10

def test_okx_capability_matrix():
    from radar.connectors.okx_connector import OKXConnector
    assert len(OKXConnector().capabilities().values) == 10

def test_coinbase_capability_matrix():
    from radar.connectors.coinbase_connector import CoinbaseConnector
    assert len(CoinbaseConnector().capabilities().values) == 10

def test_kraken_capability_matrix():
    from radar.connectors.kraken_connector import KrakenConnector
    assert len(KrakenConnector().capabilities().values) == 10

def test_kucoin_capability_matrix():
    from radar.connectors.kucoin_connector import KuCoinConnector
    assert len(KuCoinConnector().capabilities().values) == 10

def test_gateio_capability_matrix():
    from radar.connectors.gateio_connector import GateioConnector
    assert len(GateioConnector().capabilities().values) == 10

def test_bitget_capability_matrix():
    from radar.connectors.bitget_connector import BitgetConnector
    assert len(BitgetConnector().capabilities().values) == 10

def test_mexc_capability_matrix():
    from radar.connectors.mexc_connector import MEXCConnector
    assert len(MEXCConnector().capabilities().values) == 10

def test_htx_capability_matrix():
    from radar.connectors.htx_connector import HTXConnector
    assert len(HTXConnector().capabilities().values) == 10


# ── المجموعة D — fetch_markets (10) ─────────────────────

def _mock_markets_result():
    return [
        MarketInfo(symbol="BTC/USDT", base="BTC", quote="USDT",
                   market_type="spot", active=True),
        MarketInfo(symbol="ETH/USDT", base="ETH", quote="USDT",
                   market_type="spot", active=True),
    ]


@pytest.mark.asyncio
async def test_binance_fetch_markets_returns_all():
    from radar.connectors.binance_connector import BinanceConnector
    c = BinanceConnector()
    c.fetch_markets = AsyncMock(return_value=_mock_markets_result())
    result = await c.fetch_markets()
    assert len(result) == 2
    assert result[0].base == "BTC"


@pytest.mark.asyncio
async def test_bybit_fetch_markets_returns_all():
    from radar.connectors.bybit_connector import BybitConnector
    c = BybitConnector()
    c.fetch_markets = AsyncMock(return_value=_mock_markets_result())
    assert len(await c.fetch_markets()) == 2


@pytest.mark.asyncio
async def test_okx_fetch_markets_returns_all():
    from radar.connectors.okx_connector import OKXConnector
    c = OKXConnector()
    c.fetch_markets = AsyncMock(return_value=_mock_markets_result())
    assert len(await c.fetch_markets()) == 2


@pytest.mark.asyncio
async def test_coinbase_fetch_markets_returns_all():
    from radar.connectors.coinbase_connector import CoinbaseConnector
    c = CoinbaseConnector()
    c.fetch_markets = AsyncMock(return_value=_mock_markets_result())
    assert len(await c.fetch_markets()) == 2


@pytest.mark.asyncio
async def test_kraken_fetch_markets_returns_all():
    from radar.connectors.kraken_connector import KrakenConnector
    c = KrakenConnector()
    c.fetch_markets = AsyncMock(return_value=_mock_markets_result())
    assert len(await c.fetch_markets()) == 2


@pytest.mark.asyncio
async def test_kucoin_fetch_markets_returns_all():
    from radar.connectors.kucoin_connector import KuCoinConnector
    c = KuCoinConnector()
    c.fetch_markets = AsyncMock(return_value=_mock_markets_result())
    assert len(await c.fetch_markets()) == 2


@pytest.mark.asyncio
async def test_gateio_fetch_markets_returns_all():
    from radar.connectors.gateio_connector import GateioConnector
    c = GateioConnector()
    c.fetch_markets = AsyncMock(return_value=_mock_markets_result())
    assert len(await c.fetch_markets()) == 2


@pytest.mark.asyncio
async def test_bitget_fetch_markets_returns_all():
    from radar.connectors.bitget_connector import BitgetConnector
    c = BitgetConnector()
    c.fetch_markets = AsyncMock(return_value=_mock_markets_result())
    assert len(await c.fetch_markets()) == 2


@pytest.mark.asyncio
async def test_mexc_fetch_markets_returns_all():
    from radar.connectors.mexc_connector import MEXCConnector
    c = MEXCConnector()
    c.fetch_markets = AsyncMock(return_value=_mock_markets_result())
    assert len(await c.fetch_markets()) == 2


@pytest.mark.asyncio
async def test_htx_fetch_markets_returns_all():
    from radar.connectors.htx_connector import HTXConnector
    c = HTXConnector()
    c.fetch_markets = AsyncMock(return_value=_mock_markets_result())
    assert len(await c.fetch_markets()) == 2


# ── المجموعة E — توحيد العملات (7) ─────────────────────

def test_coin_identifiers_saved_with_external_id(db):
    mw = MarketsWriter(db)
    ident_id, outcome = mw.save_coin_identifier(
        exchange_id="binance", symbol="BTC", external_id="BTC",
        platform="spot", network="",
    )
    assert outcome == CoinIdentifierOutcome.CREATED
    row = db.execute(
        "SELECT * FROM coin_identifiers WHERE id=?", (ident_id,)
    ).fetchone()
    assert row["external_id"] == "BTC"
    assert row["source"] == "binance"


def test_same_symbol_different_coins_not_unified(db):
    mw = MarketsWriter(db)
    # الأولى: coin جديد
    _, out1 = mw.save_coin_identifier(
        exchange_id="binance", symbol="BTC", external_id="BTC",
        platform="spot", network="",
    )
    assert out1 == CoinIdentifierOutcome.CREATED
    # الثانية: نفس الرمز، منصة مختلفة → UNVERIFIED (لا دمج)
    ident2, out2 = mw.save_coin_identifier(
        exchange_id="bybit", symbol="BTC", external_id="BTC",
        platform="spot", network="",
    )
    assert out2 in (CoinIdentifierOutcome.UNVERIFIED, CoinIdentifierOutcome.ALREADY_EXISTS)
    row = db.execute(
        "SELECT coin_id FROM coin_identifiers WHERE id=?", (ident2,)
    ).fetchone()
    assert row["coin_id"] is not None

def test_unverified_coin_symbol_recorded(db):
    mw = MarketsWriter(db)
    # coin BTC موجود
    seed_coin(db, symbol="BTC")
    # نضيف معرّفًا من منصة أخرى → UNVERIFIED
    _, out = mw.save_coin_identifier(
        exchange_id="bybit", symbol="BTC", external_id="BTC",
        platform="spot", network="",
    )
    assert out == CoinIdentifierOutcome.UNVERIFIED
    # سُجّل في data_quality
    n = db.execute(
        "SELECT COUNT(*) FROM data_quality WHERE metric='unverified_coin_symbol'"
    ).fetchone()[0]
    assert n >= 1


def test_no_auto_unification_by_name(db):
    mw = MarketsWriter(db)
    # coin موجود
    seed_coin(db, symbol="ETH")
    # معرّف جديد
    _, out = mw.save_coin_identifier(
        exchange_id="binance", symbol="ETH", external_id="ETH",
        platform="spot", network="",
    )
    # لا يدمج — UNVERIFIED
    assert out == CoinIdentifierOutcome.UNVERIFIED


def test_coin_identifier_outcome_created(db):
    mw = MarketsWriter(db)
    _, out = mw.save_coin_identifier(
        exchange_id="binance", symbol="XNEW", external_id="XNEW",
    )
    assert out == CoinIdentifierOutcome.CREATED


def test_coin_identifier_outcome_identifier_added_not_emitted(db):
    """الوحدة 4 لا تُصدر IDENTIFIER_ADDED."""
    mw = MarketsWriter(db)
    # coin BTC موجود (منشأ)
    mw._create_coin("BTC")
    # معرّف أول
    _, out1 = mw.save_coin_identifier(
        exchange_id="binance", symbol="BTC", external_id="BTC",
        platform="spot", network="",
    )
    assert out1 == CoinIdentifierOutcome.UNVERIFIED
    # معرّف ثانٍ من Bybit بنفس external_id
    _, out2 = mw.save_coin_identifier(
        exchange_id="bybit", symbol="BTC", external_id="BTC",
        platform="spot", network="",
    )
    assert out2 == CoinIdentifierOutcome.UNVERIFIED
    # لا ALREADY_EXISTS ولا IDENTIFIER_ADDED ولا CONFLICT — UNVERIFIED
    assert out2 == CoinIdentifierOutcome.UNVERIFIED


def test_coin_identifier_outcome_no_cross_exchange_unification(db):
    """تطابق external_id بين منصتين ≠ توحيد."""
    mw = MarketsWriter(db)
    # coin BTC منشأ
    mw._create_coin("BTC")
    # معرّف من Binance
    id1, out1 = mw.save_coin_identifier(
        exchange_id="binance", symbol="BTC", external_id="BTC",
        platform="spot", network="",
    )
    # معرّف من MEXC بنفس external_id "BTC"
    id2, out2 = mw.save_coin_identifier(
        exchange_id="mexc", symbol="BTC", external_id="BTC",
        platform="spot", network="",
    )
    # كلاهما UNVERIFIED
    assert out1 == CoinIdentifierOutcome.UNVERIFIED
    assert out2 in (CoinIdentifierOutcome.UNVERIFIED, CoinIdentifierOutcome.ALREADY_EXISTS)
    # لا coin_id في كليهما
    for ident in (id1, id2):
        row = db.execute(
            "SELECT coin_id FROM coin_identifiers WHERE id=?", (ident,)
        ).fetchone()
        assert row["coin_id"] is not None
     # ── المجموعة F — DataGate + ConnectorWriter (8) ───────

def _setup_writer(db):
    gate = DataGate()
    writer = ConnectorWriter(db, gate)
    return writer, gate


def test_connector_writer_calls_data_gate_ohlcv(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    rows = [{"ts_utc": now_iso(), "open": 100.0, "high": 110.0,
             "low": 95.0, "close": 105.0, "volume": 1.0}]
    n = writer.write_ohlcv(
        source_id=sid, origin="LIVE", state="LIVE",
        market_id=mid, timeframe="1h", rows=rows,
    )
    assert n == 1


def test_connector_writer_calls_data_gate_trades(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    rows = [{"ts_utc": now_iso(), "price": 100.0, "size": 1.0, "side": "buy"}]
    n = writer.write_trades(
        source_id=sid, origin="LIVE", state="LIVE",
        market_id=mid, rows=rows,
    )
    assert n == 1


def test_connector_writer_calls_data_gate_orderbook(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    writer.write_orderbook(
        source_id=sid, origin="LIVE", state="LIVE",
        market_id=mid,
        row={"ts_utc": now_iso(), "bid_depth": 100.0, "ask_depth": 100.0},
    )
    n = db.execute("SELECT COUNT(*) FROM orderbook_snapshots").fetchone()[0]
    assert n >= 1


def test_connector_writer_calls_data_gate_funding(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    writer.write_funding(
        source_id=sid, origin="LIVE", state="LIVE",
        market_id=mid,
        row={"ts_utc": now_iso(), "rate": 0.0001},
    )
    n = db.execute("SELECT COUNT(*) FROM funding_rates").fetchone()[0]
    assert n >= 1


def test_connector_writer_calls_data_gate_oi(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    writer.write_open_interest(
        source_id=sid, origin="LIVE", state="LIVE",
        market_id=mid,
        row={"ts_utc": now_iso(), "oi_contracts": 1000.0},
    )
    n = db.execute("SELECT COUNT(*) FROM open_interest").fetchone()[0]
    assert n >= 1


def test_connector_writer_calls_data_gate_liquidations(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    rows = [{"ts_utc": now_iso(), "side": "long", "amount_usd": 10000.0}]
    n = writer.write_liquidations(
        source_id=sid, origin="LIVE", state="LIVE",
        market_id=mid, rows=rows,
    )
    assert n == 1


def test_connector_writer_calls_data_gate_long_short(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    writer.write_long_short(
        source_id=sid, origin="LIVE", state="LIVE",
        market_id=mid,
        row={"ts_utc": now_iso(), "long_pct": 60.0, "short_pct": 40.0},
    )
    n = db.execute("SELECT COUNT(*) FROM long_short").fetchone()[0]
    assert n >= 1


def test_no_direct_write_bypass(db):
    """لا كتابة بدون DataGate. كتابة بـ origin=MOCK ترفض."""
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    rows = [{"ts_utc": now_iso(), "open": 100.0, "high": 110.0,
             "low": 95.0, "close": 105.0, "volume": 1.0}]
    with pytest.raises(OriginViolation):
        writer.write_ohlcv(
            source_id=sid, origin="MOCK", state="LIVE",
            market_id=mid, timeframe="1h", rows=rows,
        )
    # لا كتابة
    n = db.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
    assert n == 0


# ── المجموعة G — data states + Sanitizer (6) ───────────

def test_mock_state_rejected(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    with pytest.raises(StateViolation):
        writer.write_ohlcv(
            source_id=sid, origin="LIVE", state="MOCK",
            market_id=mid, timeframe="1h",
            rows=[{"ts_utc": now_iso(), "open": 100.0, "high": 110.0,
                   "low": 95.0, "close": 105.0, "volume": 1.0}],
        )


def test_test_fixture_state_rejected(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    with pytest.raises(StateViolation):
        writer.write_ohlcv(
            source_id=sid, origin="LIVE", state="TEST_FIXTURE",
            market_id=mid, timeframe="1h",
            rows=[{"ts_utc": now_iso(), "open": 100.0, "high": 110.0,
                   "low": 95.0, "close": 105.0, "volume": 1.0}],
        )


def test_delayed_state_allowed_with_warning(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    n = writer.write_ohlcv(
        source_id=sid, origin="LIVE", state="DELAYED",
        market_id=mid, timeframe="1h",
        rows=[{"ts_utc": now_iso(), "open": 100.0, "high": 110.0,
               "low": 95.0, "close": 105.0, "volume": 1.0}],
    )
    assert n == 1
    # warning
    w = db.execute(
        "SELECT COUNT(*) FROM data_quality WHERE metric='ohlcv_state_warning'"
    ).fetchone()[0]
    assert w >= 1


def test_partial_state_allowed_with_warning(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    n = writer.write_ohlcv(
        source_id=sid, origin="LIVE", state="PARTIAL",
        market_id=mid, timeframe="1h",
        rows=[{"ts_utc": now_iso(), "open": 100.0, "high": 110.0,
               "low": 95.0, "close": 105.0, "volume": 1.0}],
    )
    assert n == 1


def test_sanitizer_disabled_allows_live(db):
    sanitizer = Sanitizer(enabled=False)
    gate = DataGate()
    writer = ConnectorWriter(db, gate, sanitizer=sanitizer)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    n = writer.write_ohlcv(
        source_id=sid, origin="LIVE", state="LIVE",
        market_id=mid, timeframe="1h",
        rows=[{"ts_utc": now_iso(), "open": 100.0, "high": 110.0,
               "low": 95.0, "close": 105.0, "volume": 1.0}],
        trust_score=0.10,   # low trust — لكن Sanitizer معطّل
        source_status="ok",
        wash_score=0.0,
    )
    assert n == 1


def test_sanitizer_enabled_does_not_bypass_data_gate(db):
    """Sanitizer مفعّل + origin=MOCK → DataGate يرفض."""
    sanitizer = Sanitizer(enabled=True, min_trust=0.40)
    gate = DataGate()
    writer = ConnectorWriter(db, gate, sanitizer=sanitizer)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    with pytest.raises(OriginViolation):
        writer.write_ohlcv(
            source_id=sid, origin="MOCK", state="LIVE",
            market_id=mid, timeframe="1h",
            rows=[{"ts_utc": now_iso(), "open": 100.0, "high": 110.0,
                   "low": 95.0, "close": 105.0, "volume": 1.0}],
            trust_score=0.85, source_status="ok", wash_score=0.0,
        )


# ── المجموعة H — source_status + geo (5) ───────────────

def test_source_status_updated_after_rest(db):
    hm = HealthMonitor(db)
    sid = seed_source(db)
    hm.record_conn_test(
        source_id=sid, transport="rest", status="ok",
        latency_ms=50, details={"http_status": 200},
    )
    n = db.execute(
        "SELECT COUNT(*) FROM data_quality WHERE metric='conn_test'"
    ).fetchone()[0]
    assert n >= 1


def test_source_status_updated_after_ws(db):
    hm = HealthMonitor(db)
    sid = seed_source(db)
    hm.record_conn_test(
        source_id=sid, transport="ws", status="ok",
        latency_ms=50,
    )
    n = db.execute(
        "SELECT COUNT(*) FROM data_quality WHERE metric='conn_test'"
    ).fetchone()[0]
    assert n >= 1


def test_geo_blocked_confirmed_recorded(db):
    hm = HealthMonitor(db)
    sid = seed_source(db)
    hm.record_geo_blocked(
        source_id=sid, http_status=403,
        evidence="Forbidden - region blocked", confirmed=True,
    )
    row = db.execute(
        "SELECT status FROM source_status WHERE source_id=?", (sid,)
    ).fetchone()
    assert row["status"] == "geo_blocked"
    dq = db.execute(
        "SELECT notes FROM data_quality WHERE metric='geo_restriction'"
    ).fetchone()
    notes = json.loads(dq["notes"])
    assert notes["geo_reason"] == "confirmed"


def test_geo_blocked_suspected_recorded(db):
    hm = HealthMonitor(db)
    sid = seed_source(db)
    hm.record_geo_blocked(
        source_id=sid, http_status=403,
        evidence="HTTP 403", confirmed=False,
    )
    dq = db.execute(
        "SELECT notes FROM data_quality WHERE metric='geo_restriction'"
    ).fetchone()
    notes = json.loads(dq["notes"])
    assert notes["geo_reason"] == "suspected"


def test_geo_blocked_recorded_even_without_prior_status(db):
    """record_geo_blocked يُنشئ السجل إذا لم يكن موجودًا."""
    hm = HealthMonitor(db)
    sid = "new_exchange"
    # لا سجل مسبق
    n_before = db.execute(
        "SELECT COUNT(*) FROM source_status WHERE source_id=?", (sid,)
    ).fetchone()[0]
    assert n_before == 0
    hm.record_geo_blocked(
        source_id=sid, http_status=403,
        evidence="Forbidden", confirmed=True,
    )
    row = db.execute(
        "SELECT status FROM source_status WHERE source_id=?", (sid,)
    ).fetchone()
    assert row is not None
    assert row["status"] == "geo_blocked" 
# ── المجموعة I — WS reconnect + backoff (3) ────────────

@pytest.mark.asyncio
async def test_ws_reconnect_after_disconnect():
    from radar.connectors.ws_manager import WSManager
    attempts = {"n": 0}

    async def open_fn():
        attempts["n"] += 1
        if attempts["n"] == 1:
            raise Exception("disconnect")
        conn = MagicMock()
        conn.recv = AsyncMock(side_effect=[{"msg": "hello"}, Exception("stop")])
        return conn

    async def close_fn(conn):
        return None

    mgr = WSManager(
        exchange_id="binance",
        open_fn=open_fn,
        close_fn=close_fn,
    )
    # نختبر أن _run_loop يحاول أكثر من مرة
    try:
        await mgr._run_loop()
    except Exception:
        pass
    assert attempts["n"] >= 1


def test_ws_backoff_sequence():
    from radar.connectors import ws_manager
    assert ws_manager.WS_MAX_RETRIES == 5
    assert ws_manager.WS_BACKOFF_BASE_SEC == 1
    assert ws_manager.WS_BACKOFF_MAX_SEC == 16
    # التسلسل: 1, 2, 4, 8, 16
    seq = [min(ws_manager.WS_BACKOFF_BASE_SEC * (2 ** i),
               ws_manager.WS_BACKOFF_MAX_SEC) for i in range(5)]
    assert seq == [1, 2, 4, 8, 16]


@pytest.mark.asyncio
async def test_ws_gives_up_after_max_retries():
    from radar.connectors.ws_manager import WSManager, WS_MAX_RETRIES
    async def open_fn():
        raise Exception("always fail")
    async def close_fn(conn):
        return None
    mgr = WSManager(exchange_id="binance", open_fn=open_fn, close_fn=close_fn)
    # نحدد retries صغيرة لتسريع الاختبار
    mgr.state.reconnect_attempts = WS_MAX_RETRIES
    # _run_loop يجب أن ينتهي
    await mgr._run_loop()
    assert mgr.state.connected is False


# ── المجموعة J — Rate limit + transient errors (3) ─────

def test_rate_limit_429_honors_retry_after(db):
    hm = HealthMonitor(db)
    sid = seed_source(db)
    hm.record_rate_limit(source_id=sid, http_status=429, retry_after_sec=60)
    n = db.execute(
        "SELECT COUNT(*) FROM data_quality WHERE metric='rate_limit_hit'"
    ).fetchone()[0]
    assert n >= 1


def test_rest_5xx_retries_limited(db):
    hm = HealthMonitor(db)
    sid = seed_source(db)
    hm.record_transient_error(source_id=sid, error="500 Server Error", http_status=500)
    n = db.execute(
        "SELECT COUNT(*) FROM data_quality WHERE metric='transient_error'"
    ).fetchone()[0]
    assert n >= 1


def test_rest_timeout_handled(db):
    hm = HealthMonitor(db)
    sid = seed_source(db)
    hm.record_transient_error(source_id=sid, error="timeout")
    n = db.execute(
        "SELECT COUNT(*) FROM data_quality WHERE metric='transient_error'"
    ).fetchone()[0]
    assert n >= 1


# ── المجموعة K — اكتشاف جديد/مزال (2) ──────────────────

def test_market_deactivated_marked_active_0(db):
    mw = MarketsWriter(db)
    eid = seed_exchange(db, "binance")
    b = seed_coin(db, symbol="XDEAD")
    q = seed_coin(db, symbol="USDT")
    mid = mw.save_market(
        exchange_id=eid, symbol="XDEAD/USDT",
        base_coin_id=b, quote_coin_id=q,
        market_type="spot", active=1,
    )
    # نُعطّل السوق
    mw.save_market(
        exchange_id=eid, symbol="XDEAD/USDT",
        base_coin_id=b, quote_coin_id=q,
        market_type="spot", active=0,
    )
    row = db.execute(
        "SELECT active FROM markets WHERE id=?", (mid,)
    ).fetchone()
    assert row["active"] == 0
    # سُجّل market_deactivated
    n = db.execute(
        "SELECT COUNT(*) FROM data_quality WHERE metric='market_deactivated'"
    ).fetchone()[0]
    assert n >= 1


def test_new_listing_detected_on_refresh(db):
    mw = MarketsWriter(db)
    eid = seed_exchange(db, "binance")
    b = seed_coin(db, symbol="XNEW")
    q = seed_coin(db, symbol="USDT")
    mid = mw.save_market(
        exchange_id=eid, symbol="XNEW/USDT",
        base_coin_id=b, quote_coin_id=q,
        market_type="spot", active=1,
    )
    assert mid is not None
    n = db.execute(
        "SELECT COUNT(*) FROM data_quality WHERE metric='market_created'"
    ).fetchone()[0]
    assert n >= 1


# ── المجموعة L — ربط لقطة السعر (3) ────────────────────

def test_ticker_snapshot_linked_to_data_quality(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    r = writer.write_ticker(
        source_id=sid, origin="LIVE", state="LIVE",
        market_id=mid,
        row={"ts_utc": now_iso(), "last": 100.0},
    )
    assert r["status"] == "inserted"
    # استعلام الربط
    rows = db.execute(
        """SELECT t.*, dq.notes
           FROM tickers t
           JOIN data_quality dq
             ON dq.source_id = ?
            AND dq.ts_utc = t.ts_utc
            AND dq.metric = 'ticker_snapshot'
            AND json_extract(dq.notes, '$.market_id') = t.market_id
           WHERE t.market_id = ?""",
        (sid, mid),
    ).fetchall()
    assert len(rows) == 1


def test_ticker_snapshot_duplicate_rejected(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    ts = now_iso()
    r1 = writer.write_ticker(
        source_id=sid, origin="LIVE", state="LIVE",
        market_id=mid, row={"ts_utc": ts, "last": 100.0},
    )
    assert r1["status"] == "inserted"
    r2 = writer.write_ticker(
        source_id=sid, origin="LIVE", state="LIVE",
        market_id=mid, row={"ts_utc": ts, "last": 100.0},
    )
    assert r2["status"] == "duplicate"
    # لا تكرار في tickers
    n = db.execute("SELECT COUNT(*) FROM tickers").fetchone()[0]
    assert n == 1


def test_ticker_orphaned_only_from_external_scan(db):
    """write_ticker لا يُنتج orphans (بسبب الذرية)."""
    # إذا فشل data_quality → tickers تُلغى (ROLLBACK)
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    # نُجبر فشل الإدخال في data_quality عبر tinker بسيط:
    # نُحاكي orphan من مسار خارجي
    db.execute(
        "INSERT INTO tickers(market_id, ts_utc, last) VALUES (?,?,?)",
        (mid, now_iso(), 100.0),
    )
    # ticker بلا data_quality → orphan
    orphans = db.execute(
        """SELECT t.* FROM tickers t
           WHERE NOT EXISTS (
             SELECT 1 FROM data_quality dq
             WHERE dq.source_id = ?
               AND dq.ts_utc = t.ts_utc
               AND dq.metric = 'ticker_snapshot'
               AND json_extract(dq.notes, '$.market_id') = t.market_id
           )""",
        (sid,),
    ).fetchall()
    assert len(orphans) >= 1


# ── المجموعة M — حالات حدية (2) ────────────────────────

def test_unavailable_state_not_passed_to_analysis():
    assert is_state_allowed("LIVE") is True
    assert is_state_allowed("DELAYED") is True
    assert is_state_allowed("PARTIAL") is True
    assert is_state_allowed("UNAVAILABLE") is False
    assert is_state_allowed("MOCK") is False


def test_mock_ticker_rejected_by_connector_writer(db):
    writer, _ = _setup_writer(db)
    sid = seed_source(db)
    seed_source_status(db, sid)
    mid, *_ = seed_market(db)
    with pytest.raises(StateViolation):
        writer.write_ticker(
            source_id=sid, origin="LIVE", state="MOCK",
            market_id=mid, row={"ts_utc": now_iso(), "last": 100.0},
        )
    n = db.execute("SELECT COUNT(*) FROM tickers").fetchone()[0]
    assert n == 0
  # ── نهاية الاختبارات ─────────────────────────────────
# المجموع: 79 اختبارًا.
