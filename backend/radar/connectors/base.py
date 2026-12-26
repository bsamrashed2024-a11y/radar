"""BaseConnector — الواجهة المجردة لكل موصل منصة.

كل موصل (Binance, Bybit, ...) يجب أن يرث من هذه الواجهة وينفذ:
- test_rest()
- test_ws()
- fetch_markets()
- fetch_ohlcv()
- fetch_trades()
- fetch_orderbook()
- fetch_derivatives()
- capabilities()

لا منطق مشترك — فقط الواجهة.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from radar.connectors.capability import CapabilityMatrix
from radar.connectors.smart_connection import SmartConnection


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


@dataclass
class ConnTestResult:
    """نتيجة اختبار اتصال (REST أو WS)."""
    exchange_id: str
    transport: str              # 'rest' | 'ws'
    status: str                 # ok | unavailable | geo_blocked | needs_custom_adapter | partial | timeout
    latency_ms: int | None = None
    error: str | None = None
    tested_at: str = field(default_factory=_now_utc)
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class MarketInfo:
    """معلومات سوق (زوج تداول)."""
    symbol: str
    base: str
    quote: str
    market_type: str            # spot | futures | swap
    active: bool
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass
class OhlcvRow:
    ts_utc: str
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass
class TickerRow:
    ts_utc: str
    bid: float | None = None
    ask: float | None = None
    last: float | None = None
    volume_24h: float | None = None
    change_24h_pct: float | None = None
    source_ts: str | None = None


class BaseConnector(ABC):
    """الواجهة المجردة لكل موصل."""

    exchange_id: str = ""

    def __init__(self, *, timeout_rest: float = 10.0,
                 timeout_ws_connect: float = 10.0,
                 timeout_ws_first_msg: float = 10.0):
        self.timeout_rest = timeout_rest
        self.timeout_ws_connect = timeout_ws_connect
        self.timeout_ws_first_msg = timeout_ws_first_msg
        self._capabilities: CapabilityMatrix | None = None
        self.smart_connection = SmartConnection()

    # ── اختبار الاتصال ──────────────────────────────

    @abstractmethod
    async def test_rest(self) -> ConnTestResult:
        """اختبار REST (ping + fetch_markets + ...)."""

    @abstractmethod
    async def test_ws(self, test_symbol: str | None = None) -> ConnTestResult:
        """اختبار WebSocket (اتصال + اشتراك + أول رسالة)."""

    # ── جلب البيانات ────────────────────────────────

    @abstractmethod
    async def fetch_markets(self) -> list[MarketInfo]:
        """جلب جميع الأسواق المتاحة (مع دعم الصفحات)."""

    @abstractmethod
    async def fetch_ohlcv(
        self, symbol: str, timeframe: str,
        since: str | None = None, limit: int = 100,
    ) -> list[OhlcvRow]:
        """جلب شموع OHLCV."""

    @abstractmethod
    async def fetch_trades(
        self, symbol: str, since: str | None = None, limit: int = 100,
    ) -> list[dict]:
        """جلب التداولات الأخيرة."""

    @abstractmethod
    async def fetch_orderbook(
        self, symbol: str, limit: int = 20,
    ) -> dict:
        """جلب دفتر الأوامر (bid, ask)."""

    async def fetch_orderbook_snapshot(self, symbol: str, limit: int = 20):
        """Fetch and normalize a REST-only point-in-time book.

        The returned snapshot is UNVERIFIED/PARTIAL and carries no invented
        sequence identity. Existing connector subclasses remain compatible.
        """
        raw = await self.fetch_orderbook(symbol, limit)
        from radar.b01.rest_orderbooks import normalize_rest_snapshot
        return normalize_rest_snapshot(
            self.exchange_id, raw, expected_symbol=symbol, depth_limit=limit
        )

    @abstractmethod
    async def fetch_derivatives(self, symbol: str | None = None) -> dict | None:
        """جلب بيانات المشتقات (funding, OI, ...) إن كانت مدعومة."""

    async def fetch_ticker_raw(self, symbol: str) -> dict | None:
        """Return the exchange's raw ticker, or None when not implemented.

        This intentionally remains concrete to preserve compatibility with
        existing and test-only BaseConnector subclasses.
        """
        return None

    # ── القدرات ─────────────────────────────────────

    def capabilities(self) -> CapabilityMatrix:
        if self._capabilities is None:
            self._capabilities = CapabilityMatrix(exchange_id=self.exchange_id)
        return self._capabilities

    # ── أدوات مساعدة ─────────────────────────────────

    async def request_with_retry(self, request_fn, *args, **kwargs):
        return await self.smart_connection.request(request_fn, *args, **kwargs)

    async def diagnose_endpoint_dns(self, host: str, *, port: int = 443) -> dict[str, Any]:
        return await self.smart_connection.diagnose_dns(host, port=port)

    def pick_test_symbol(self, markets: list[MarketInfo]) -> str | None:
        """يختار زوج اختبار مناسب (BTC/USDT أولًا، وإلا أي زوج نشط)."""
        for m in markets:
            if m.base == "BTC" and m.quote == "USDT":
                return m.symbol
        for m in markets:
            if m.base == "BTC":
                return m.symbol
        for m in markets:
            if m.active:
                return m.symbol
        return None
