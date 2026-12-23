"""Binance Connector — موصل مستقل لمنصة Binance.

- REST: https://api.binance.com
- WS: wss://stream.binance.com:9443
- لا منطق مشترك — مستقل تمامًا.
- جميع البيانات عبر API العام (بلا مفاتيح).
"""
from __future__ import annotations

import asyncio

import json
from datetime import datetime, timezone
from typing import Any

import httpx

from radar.connectors.base import (
    BaseConnector, ConnTestResult, MarketInfo, OhlcvRow,
)
from radar.connectors.capability import CapabilityMatrix, CapabilityValue

REST_BASE = "https://api.binance.com"
WS_URL = "wss://stream.binance.com:9443/ws/btcusdt@ticker"


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


class BinanceConnector(BaseConnector):
    exchange_id = "binance"

    async def test_rest(self) -> ConnTestResult:
        t0 = datetime.now(timezone.utc)
        try:
            async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
                r = await client.get(f"{REST_BASE}/api/v3/ping")
                latency_ms = int((datetime.now(timezone.utc) - t0).total_seconds() * 1000)
                if r.status_code == 451:
                    return ConnTestResult(
                        exchange_id=self.exchange_id,
                        transport="rest",
                        status="geo_blocked",
                        latency_ms=latency_ms,
                        error=f"HTTP {r.status_code}",
                        details={"http_status": r.status_code},
                    )
                if r.status_code == 200:
                    return ConnTestResult(
                        exchange_id=self.exchange_id,
                        transport="rest",
                        status="ok",
                        latency_ms=latency_ms,
                        details={"http_status": 200},
                    )
                return ConnTestResult(
                    exchange_id=self.exchange_id,
                    transport="rest",
                    status="partial",
                    latency_ms=latency_ms,
                    error=f"HTTP {r.status_code}",
                    details={"http_status": r.status_code},
                )
        except Exception as e:
            return ConnTestResult(
                exchange_id=self.exchange_id,
                transport="rest",
                status="timeout" if isinstance(e, TimeoutError) or "timeout" in type(e).__name__.lower() else "unavailable",
                error=str(e),
            )

    async def test_ws(self, test_symbol: str | None = None) -> ConnTestResult:
        t0 = datetime.now(timezone.utc)
        try:
            import websockets
            async with websockets.connect(
                WS_URL, open_timeout=self.timeout_ws_connect
            ) as ws:
                msg = await asyncio.wait_for(ws.recv(), timeout=self.timeout_ws_first_msg)
                latency_ms = int((datetime.now(timezone.utc) - t0).total_seconds() * 1000)
                return ConnTestResult(
                    exchange_id=self.exchange_id,
                    transport="ws",
                    status="ok",
                    latency_ms=latency_ms,
                    details={"first_msg_size": len(str(msg))},
                )
        except Exception as e:
            response = getattr(e, "response", None)
            http_status = getattr(response, "status_code", None)
            status = "geo_blocked" if http_status == 451 else (
                "timeout" if isinstance(e, TimeoutError) or "timeout" in type(e).__name__.lower()
                else "unavailable"
            )
            return ConnTestResult(
                exchange_id=self.exchange_id,
                transport="ws",
                status=status,
                error=str(e),
                details={"http_status": http_status} if http_status else {},
            )
                status="timeout" if isinstance(e, TimeoutError) or "timeout" in type(e).__name__.lower() else "unavailable",
                error=str(e),
            )

    async def fetch_markets(self) -> list[MarketInfo]:
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            r = await client.get(f"{REST_BASE}/api/v3/exchangeInfo")
            data = r.json()
            out: list[MarketInfo] = []
            for s in data.get("symbols", []):
                out.append(MarketInfo(
                    symbol=s.get("symbol", ""),
                    base=s.get("baseAsset", ""),
                    quote=s.get("quoteAsset", ""),
                    market_type="spot",
                    active=(s.get("status") == "TRADING"),
                    raw=s,
                ))
            return out

    async def fetch_ohlcv(self, symbol: str, timeframe: str,
                          since: str | None = None, limit: int = 100) -> list[OhlcvRow]:
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            params = {"symbol": symbol.replace("/", ""),
                      "interval": timeframe, "limit": limit}
            r = await client.get(f"{REST_BASE}/api/v3/klines", params=params)
            data = r.json()
            out: list[OhlcvRow] = []
            for k in data:
                out.append(OhlcvRow(
                    ts_utc=datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc).strftime(
                        "%Y-%m-%dT%H:%M:%S.%fZ"),
                    open=float(k[1]), high=float(k[2]), low=float(k[3]),
                    close=float(k[4]), volume=float(k[5]),
                ))
            return out

    async def fetch_trades(self, symbol: str, since: str | None = None,
                           limit: int = 100) -> list[dict]:
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            params = {"symbol": symbol.replace("/", ""), "limit": limit}
            r = await client.get(f"{REST_BASE}/api/v3/trades", params=params)
            return r.json()

    async def fetch_orderbook(self, symbol: str, limit: int = 20) -> dict:
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            params = {"symbol": symbol.replace("/", ""), "limit": limit}
            r = await client.get(f"{REST_BASE}/api/v3/depth", params=params)
            return r.json()

    async def fetch_derivatives(self, symbol: str | None = None) -> dict | None:
        return None

    def capabilities(self) -> CapabilityMatrix:
        cm = CapabilityMatrix(exchange_id=self.exchange_id)
        cm.set("spot_ohlcv", CapabilityValue.UNTESTED)
        cm.set("spot_trades", CapabilityValue.UNTESTED)
        cm.set("spot_orderbook", CapabilityValue.UNTESTED)
        cm.set("futures_ohlcv", CapabilityValue.UNTESTED)
        cm.set("funding_rate", CapabilityValue.UNTESTED)
        cm.set("open_interest", CapabilityValue.UNTESTED)
        cm.set("liquidations", CapabilityValue.UNTESTED)
        cm.set("long_short_ratio", CapabilityValue.UNTESTED)
        cm.set("ws_public", CapabilityValue.UNTESTED)
        cm.set("ws_derivatives", CapabilityValue.UNTESTED)
        return cm
