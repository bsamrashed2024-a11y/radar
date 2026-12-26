"""Yahoo Finance chart adapter (unofficial, delayed/availability not guaranteed)."""
from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Any

import httpx


class SourceUnavailable(RuntimeError):
    pass


class YahooSource:
    SOURCE_ID = "yahoo_finance"
    BASE_URL = "https://query1.finance.yahoo.com/v8/finance/chart"

    def __init__(self, client: httpx.Client | None = None, timeout: float = 12.0):
        self.client = client or httpx.Client(timeout=timeout, headers={"User-Agent": "RadarMarketVision/0.1"})
        self._owns_client = client is None

    def close(self) -> None:
        if self._owns_client:
            self.client.close()

    def fetch_chart(self, symbol: str, *, interval: str = "1d", range_: str = "1mo") -> dict[str, Any]:
        started = time.perf_counter()
        try:
            response = self.client.get(
                f"{self.BASE_URL}/{symbol}",
                params={"interval": interval, "range": range_, "events": "div,splits"},
            )
            latency_ms = (time.perf_counter() - started) * 1000
            if response.status_code == 429:
                raise SourceUnavailable("yahoo_rate_limited")
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            raise SourceUnavailable(f"yahoo_request_failed:http_status_{status}") from exc
        except (httpx.HTTPError, ValueError) as exc:
            raise SourceUnavailable(f"yahoo_request_failed:{type(exc).__name__}") from exc

        results = payload.get("chart", {}).get("result") or []
        error = payload.get("chart", {}).get("error")
        if error or not results:
            raise SourceUnavailable(f"yahoo_no_chart_data:{error or symbol}")
        result = results[0]
        meta = result.get("meta") or {}
        quote_sets = (result.get("indicators") or {}).get("quote") or []
        quote = quote_sets[0] if quote_sets else {}
        timestamps = result.get("timestamp") or []
        candles = []
        for index, epoch in enumerate(timestamps):
            def at(key):
                values = quote.get(key) or []
                return values[index] if index < len(values) else None
            o, h, l, c = at("open"), at("high"), at("low"), at("close")
            if None in (o, h, l, c):
                continue
            candles.append({
                "source_ts": datetime.fromtimestamp(epoch, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
                "open": float(o), "high": float(h), "low": float(l), "close": float(c),
                "volume": float(at("volume")) if at("volume") is not None else None,
            })
        regular_time = meta.get("regularMarketTime")
        source_ts = datetime.fromtimestamp(regular_time, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z") if regular_time else (candles[-1]["source_ts"] if candles else None)
        price = meta.get("regularMarketPrice")
        if price is None and candles:
            price = candles[-1]["close"]
        if price is None:
            raise SourceUnavailable(f"yahoo_missing_price:{symbol}")
        return {
            "source_id": self.SOURCE_ID,
            "origin": "LIVE",
            "symbol": symbol,
            "price": float(price),
            "currency": meta.get("currency"),
            "source_ts": source_ts,
            "received_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
            "fetch_latency_ms": round(latency_ms, 3),
            "is_realtime": False,
            "is_revised": False,
            "is_derived": False,
            "candles": candles,
            "provider": "Yahoo Finance chart endpoint; unofficial and not guaranteed real-time",
        }
