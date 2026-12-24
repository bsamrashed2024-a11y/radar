"""Coinbase Connector — موصل مستقل لمنصة Coinbase.

- spot only (لا مشتقات).
- REST: https://api.exchange.coinbase.com
- WS: wss://ws-feed.exchange.coinbase.com
"""
from __future__ import annotations

import asyncio

from datetime import datetime, timezone

import httpx

from radar.connectors.base import (
    BaseConnector, ConnTestResult, MarketInfo, OhlcvRow,
)
from radar.connectors.capability import CapabilityMatrix, CapabilityValue
from radar.connectors.response_validation import valid_rest_probe

REST_BASE = "https://api.exchange.coinbase.com"
WS_URL = "wss://ws-feed.exchange.coinbase.com"


class CoinbaseConnector(BaseConnector):
    exchange_id = "coinbase"

    async def test_rest(self) -> ConnTestResult:
        t0 = datetime.now(timezone.utc)
        try:
            async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
                r = await self.request_with_retry(client.get, f"{REST_BASE}/time")
                latency_ms = int((datetime.now(timezone.utc) - t0).total_seconds() * 1000)
                if r.status_code == 451:
                    return ConnTestResult(self.exchange_id, "rest", "geo_blocked",
                                          latency_ms, f"HTTP {r.status_code}",
                                          details={"http_status": r.status_code})
                if r.status_code == 200 and valid_rest_probe(r, self.exchange_id):
                    return ConnTestResult(self.exchange_id, "rest", "ok",
                                          latency_ms, details={"http_status": 200})
                if r.status_code == 200:
                    return ConnTestResult(
                        self.exchange_id, "rest", "partial", latency_ms,
                        "invalid_api_payload",
                        details={"http_status": 200, "payload_valid": False},
                    )
                return ConnTestResult(self.exchange_id, "rest", "partial",
                                      latency_ms, f"HTTP {r.status_code}")
        except Exception as e:
            return ConnTestResult(self.exchange_id, "rest",
                                  "timeout" if isinstance(e, TimeoutError) or "timeout" in type(e).__name__.lower() else "unavailable",
                                  error=str(e))

    async def test_ws(self, test_symbol: str | None = None) -> ConnTestResult:
        t0 = datetime.now(timezone.utc)
        try:
            import websockets
            async with websockets.connect(
                WS_URL, open_timeout=self.timeout_ws_connect
            ) as ws:
                await ws.send('{"type":"subscribe","product_ids":["BTC-USD"],"channels":["ticker"]}')
                msg = await asyncio.wait_for(
                    ws.recv(), timeout=self.timeout_ws_first_msg
                )
                latency_ms = int((datetime.now(timezone.utc) - t0).total_seconds() * 1000)
                return ConnTestResult(
                    self.exchange_id, "ws", "ok", latency_ms,
                    details={"first_msg_size": len(str(msg))},
                )
        except Exception as exc:
            response = getattr(exc, "response", None)
            http_status = getattr(response, "status_code", None)
            status = (
                "geo_blocked" if http_status == 451 else
                "timeout" if isinstance(exc, (TimeoutError, asyncio.TimeoutError))
                or "timeout" in type(exc).__name__.lower() else
                "unavailable"
            )
            return ConnTestResult(
                self.exchange_id, "ws", status, error=str(exc),
                details={"http_status": http_status} if http_status is not None else {},
            )

    async def fetch_ticker_raw(self, symbol: str) -> dict | None:
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            response = await self.request_with_retry(
                client.get, f"{REST_BASE}/products/{symbol}/ticker",
            )
            response.raise_for_status()
            payload = response.json()
            return payload if isinstance(payload, dict) and payload else None

    async def fetch_markets(self) -> list[MarketInfo]:
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            r = await self.request_with_retry(client.get, f"{REST_BASE}/products")
            data = r.json()
            out: list[MarketInfo] = []
            for s in data:
                if not isinstance(s, dict):
                    continue
                out.append(MarketInfo(
                    symbol=s.get("id", ""),
                    base=s.get("base_currency", ""),
                    quote=s.get("quote_currency", ""),
                    market_type="spot",
                    active=bool(s.get("status") == "online"),
                    raw=s,
                ))
            return out

    async def fetch_ohlcv(self, symbol: str, timeframe: str,
                          since: str | None = None, limit: int = 100) -> list[OhlcvRow]:
        granularity = {"1m": 60, "5m": 300, "15m": 900, "1h": 3600,
                       "4h": 14400, "1d": 86400}.get(timeframe, 3600)
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            params = {"granularity": granularity}
            r = await self.request_with_retry(client.get, f"{REST_BASE}/products/{symbol}/candles",
                                 params=params)
            data = r.json()
            out: list[OhlcvRow] = []
            for k in data:
                out.append(OhlcvRow(
                    ts_utc=datetime.fromtimestamp(int(k[0]), tz=timezone.utc).strftime(
                        "%Y-%m-%dT%H:%M:%S.%fZ"),
                    open=float(k[3]), high=float(k[2]), low=float(k[1]),
                    close=float(k[4]), volume=float(k[5]),
                ))
            return out[:limit]

    async def fetch_trades(self, symbol: str, since: str | None = None,
                           limit: int = 100) -> list[dict]:
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            r = await self.request_with_retry(client.get, f"{REST_BASE}/products/{symbol}/trades")
            return r.json()[:limit]

    async def fetch_orderbook(self, symbol: str, limit: int = 20) -> dict:
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            params = {"level": 2}
            r = await self.request_with_retry(client.get, f"{REST_BASE}/products/{symbol}/book", params=params)
            return r.json()

    async def fetch_derivatives(self, symbol: str | None = None) -> dict | None:
        return None

    def capabilities(self) -> CapabilityMatrix:
        cm = CapabilityMatrix(exchange_id=self.exchange_id)
        cm.set("spot_ohlcv", CapabilityValue.UNTESTED)
        cm.set("spot_trades", CapabilityValue.UNTESTED)
        cm.set("spot_orderbook", CapabilityValue.UNTESTED)
        cm.set("futures_ohlcv", CapabilityValue.UNSUPPORTED)
        cm.set("funding_rate", CapabilityValue.UNSUPPORTED)
        cm.set("open_interest", CapabilityValue.UNSUPPORTED)
        cm.set("liquidations", CapabilityValue.UNSUPPORTED)
        cm.set("long_short_ratio", CapabilityValue.UNSUPPORTED)
        cm.set("ws_public", CapabilityValue.UNTESTED)
        cm.set("ws_derivatives", CapabilityValue.UNSUPPORTED)
        return cm
