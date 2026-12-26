"""MetalCharts free-tier spot metals adapter.

The free API key is optional at runtime configuration, but required for all
metals except the keyless gold-only endpoint. Never claims a real-time SLA.
"""
from __future__ import annotations

import os
import time
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

import httpx


class SourceUnavailable(RuntimeError):
    pass


class MetalChartsSource:
    SOURCE_ID = "metalcharts"
    BASE_URL = "https://api.metalcharts.org/v1/prices"
    GOLD_URL = "https://api.metalcharts.org/v1/gold"
    UNITS = {
        "XAU": "toz", "XAG": "toz", "XPT": "toz",
        "XPD": "toz", "HG": "lb",
    }
    MAX_SOURCE_AGE_SECONDS = 5 * 24 * 60 * 60

    def __init__(self, api_key: str | None = None, client: httpx.Client | None = None,
                 timeout: float = 12.0):
        self.api_key = (api_key if api_key is not None else os.getenv("METALCHARTS_API_KEY", "")).strip()
        self.client = client or httpx.Client(timeout=timeout)
        self._owns_client = client is None

    def close(self) -> None:
        if self._owns_client:
            self.client.close()

    @staticmethod
    def _timestamp(value: Any) -> str:
        if not isinstance(value, str) or not value.strip():
            raise SourceUnavailable("metalcharts_timestamp_missing")
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise SourceUnavailable("metalcharts_invalid_timestamp") from None
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise SourceUnavailable("metalcharts_naive_timestamp")
        return parsed.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")

    def fetch_spot(self, symbol: str) -> dict[str, Any]:
        metal = symbol.split("-", 1)[0].upper()
        if symbol != f"{metal}-USD-SPOT" or metal not in self.UNITS:
            raise SourceUnavailable(f"metalcharts_unsupported_symbol:{symbol}")
        headers = {}
        url = self.BASE_URL
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        elif metal == "XAU":
            url = self.GOLD_URL
        else:
            raise SourceUnavailable("metalcharts_api_key_missing_for_non_gold")
        started = time.perf_counter()
        try:
            response = self.client.get(url, headers=headers)
            latency = (time.perf_counter() - started) * 1000
            if response.status_code == 429:
                raise SourceUnavailable("metalcharts_rate_limited")
            if response.status_code in (401, 403):
                raise SourceUnavailable(f"metalcharts_access_denied_http_{response.status_code}")
            response.raise_for_status()
            payload = response.json()
        except SourceUnavailable:
            raise
        except httpx.HTTPStatusError as exc:
            raise SourceUnavailable(f"metalcharts_http_status_{exc.response.status_code}") from None
        except (httpx.HTTPError, ValueError) as exc:
            raise SourceUnavailable(f"metalcharts_request_failed:{type(exc).__name__}") from None

        if not isinstance(payload, dict):
            raise SourceUnavailable("metalcharts_invalid_payload")
        row = payload if url == self.GOLD_URL else (payload.get("data") or {}).get(metal)
        if not isinstance(row, dict):
            raise SourceUnavailable(f"metalcharts_symbol_missing:{metal}")
        if row.get("symbol") != metal:
            raise SourceUnavailable("metalcharts_symbol_mismatch")
        currency = row.get("currency", payload.get("currency", "USD"))
        unit = row.get("unit")
        expected_unit = self.UNITS[metal]
        if currency != "USD" or unit != expected_unit:
            raise SourceUnavailable("metalcharts_quote_unit_mismatch")
        if row.get("stale") is True or payload.get("isStale") is True:
            raise SourceUnavailable("metalcharts_stale_data")
        try:
            price = Decimal(str(row.get("price")))
        except (InvalidOperation, TypeError, ValueError):
            raise SourceUnavailable("metalcharts_invalid_price") from None
        if not price.is_finite() or price <= 0:
            raise SourceUnavailable("metalcharts_invalid_price")
        source_ts = self._timestamp(row.get("timestamp", payload.get("timestamp")))
        age = (datetime.now(timezone.utc) - datetime.fromisoformat(source_ts.replace("Z", "+00:00"))).total_seconds()
        if age < -60:
            raise SourceUnavailable("metalcharts_future_timestamp")
        if age > self.MAX_SOURCE_AGE_SECONDS:
            raise SourceUnavailable("metalcharts_stale_data")
        received = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        return {
            "source_id": self.SOURCE_ID, "origin": "LIVE", "symbol": symbol, "price": float(price),
            "source_ts": source_ts, "received_at": received,
            "fetch_latency_ms": round(latency, 3), "is_realtime": False,
            "is_revised": False, "is_derived": False,
            "provider": "MetalCharts free tier; provider timestamp and freshness validated",
            "attribution_url": "https://metalcharts.org",
        }
