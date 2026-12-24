"""HTX Connector — موصل مستقل لمنصة HTX (سابقًا Huobi)."""
from __future__ import annotations

import asyncio

from datetime import datetime, timezone

import httpx

from radar.connectors.base import (
    BaseConnector, ConnTestResult, MarketInfo, OhlcvRow,
)
from radar.connectors.capability import CapabilityMatrix, CapabilityValue
from radar.connectors.response_validation import valid_rest_probe

REST_BASE = "https://api.huobi.pro"
WS_URL = "wss://api.huobi.pro/ws"


class HTXConnector(BaseConnector):
    exchange_id = "htx"

    async def test_rest(self) -> ConnTestResult:
        t0 = datetime.now(timezone.utc)
        try:
            async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
                r = await self.request_with_retry(client.get, f"{REST_BASE}/v1/common/timestamp")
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
            async with websockets.connect(WS_URL, open_timeout=self.timeout_ws_connect) as ws:
                sub = '{"sub":"market.btcusdt.ticker","id":"1"}'
                await ws.send(sub)
                msg = await asyncio.wait_for(ws.recv(), timeout=self.timeout_ws_first_msg)
                latency_ms = int((datetime.now(timezone.utc) - t0).total_seconds() * 1000)
                return ConnTestResult(self.exchange_id, "ws", "ok", latency_ms,
                                      details={"first_msg_size": len(str(msg))})
        except Exception as e:
            response = getattr(e, "response", None)
            http_status = getattr(response, "status_code", None)
            status = "geo_blocked" if http_status == 451 else (
                "timeout" if isinstance(e, TimeoutError) or "timeout" in type(e).__name__.lower()
                else "unavailable"
            )
            return ConnTestResult(
                self.exchange_id, "ws", status, error=str(e),
                details={"http_status": http_status} if http_status is not None else {},
            )

    async def fetch_ticker_raw(self, symbol: str) -> dict | None:
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            response = await self.request_with_retry(
                client.get, f"{REST_BASE}/market/detail/merged",
                params={"symbol": symbol.replace("/", "").lower()},
            )
            response.raise_for_status()
            payload = response.json()
            return payload if isinstance(payload, dict) and payload else None

    async def fetch_markets(self) -> list[MarketInfo]:
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            r = await self.request_with_retry(client.get, f"{REST_BASE}/v1/common/symbols")
            data = r.json().get("data", [])
            out: list[MarketInfo] = []
            for s in data:
                base = s.get("base-currency", "")
                quote = s.get("quote-currency", "")
                sym = f"{base.upper()}/{quote.upper()}"
                out.append(MarketInfo(
                    symbol=sym,
                    base=base.upper(),
                    quote=quote.upper(),
                    market_type="spot",
                    active=bool(s.get("api-trading") == "ok"),
                    raw=s,
                ))
            return out

    async def fetch_ohlcv(self, symbol: str, timeframe: str,
                          since: str | None = None, limit: int = 100) -> list[OhlcvRow]:
        period = {"1m": "1min", "5m": "5min", "15m": "15min", "30m": "30min",
                  "1h": "60min", "4h": "4hour", "1d": "1day"}.get(timeframe, "60min")
        sym = symbol.replace("/", "").lower()
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            params = {"symbol": sym, "period": period, "size": limit}
            r = await self.request_with_retry(client.get, f"{REST_BASE}/market/history/kline", params=params)
            data = r.json().get("data", [])
            out: list[OhlcvRow] = []
            for k in data:
                out.append(OhlcvRow(
                    ts_utc=datetime.fromtimestamp(int(k["id"]), tz=timezone.utc).strftime(
                        "%Y-%m-%dT%H:%M:%S.%fZ"),
                    open=float(k["open"]), high=float(k["high"]),
                    low=float(k["low"]), close=float(k["close"]),
                    volume=float(k["amount"]),
                ))
            return out

    async def fetch_trades(self, symbol: str, since: str | None = None,
                           limit: int = 100) -> list[dict]:
        sym = symbol.replace("/", "").lower()
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            params = {"symbol": sym, "size": limit}
            r = await self.request_with_retry(client.get, f"{REST_BASE}/market/history/trade", params=params)
            return r.json().get("data", [])

    async def fetch_orderbook(self, symbol: str, limit: int = 20) -> dict:
        sym = symbol.replace("/", "").lower()
        async with httpx.AsyncClient(timeout=self.timeout_rest) as client:
            params = {"symbol": sym, "depth": limit, "type": "step0"}
            r = await self.request_with_retry(client.get, f"{REST_BASE}/market/depth", params=params)
            return r.json().get("tick", {})

    async def fetch_derivatives(self, symbol: str | None = None) -> dict | None:
        return None

    def capabilities(self) -> CapabilityMatrix:
        cm = CapabilityMatrix(exchange_id=self.exchange_id)
        for cap in ("spot_ohlcv", "spot_trades", "spot_orderbook", "futures_ohlcv",
                    "funding_rate", "open_interest", "liquidations",
                    "long_short_ratio", "ws_public", "ws_derivatives"):
            cm.set(cap, CapabilityValue.UNTESTED)
        return cm
