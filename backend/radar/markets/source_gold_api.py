"""Gold API public spot-metal adapter for the Radar backend.

The provider refreshes its feed approximately every 30 seconds. This adapter
validates identity, USD currency, positive price and provider timestamp; it
never describes periodic refresh as tick-by-tick streaming.
"""
from __future__ import annotations

import math
import time
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

import httpx


class SourceUnavailable(RuntimeError):
    """The provider quote cannot safely be served."""


class GoldApiSource:
    SOURCE_ID = "gold_api"
    BASE_URL = "https://api.gold-api.com/price/"
    UNITS = {
        "XAU": "USD per troy ounce",
        "XAG": "USD per troy ounce",
        "XPT": "USD per troy ounce",
        "XPD": "USD per troy ounce",
        "HG": "USD per pound",
    }
    MAX_AGE_SECONDS = 90

    def __init__(self, client: httpx.Client | None = None, timeout: float = 8.0):
        self.client = client or httpx.Client(timeout=timeout)
        self._owns_client = client is None

    def close(self) -> None:
        if self._owns_client:
            self.client.close()

    @staticmethod
    def _utc(value: Any) -> datetime:
        if not isinstance(value, str) or not value.strip():
            raise SourceUnavailable("gold_api_timestamp_missing")
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise SourceUnavailable("gold_api_timestamp_invalid") from None
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise SourceUnavailable("gold_api_timestamp_timezone_missing")
        return parsed.astimezone(timezone.utc)

    def fetch_spot(self, symbol: str) -> dict[str, Any]:
        symbol = symbol.upper()
        if symbol not in self.UNITS:
            raise SourceUnavailable("gold_api_symbol_unsupported")
        started = time.perf_counter()
        try:
            response = self.client.get(self.BASE_URL + symbol, headers={"Accept": "application/json"})
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            raise SourceUnavailable(f"gold_api_http_{exc.response.status_code}") from None
        except (httpx.HTTPError, ValueError):
            raise SourceUnavailable("gold_api_request_failed") from None

        if not isinstance(payload, dict):
            raise SourceUnavailable("gold_api_payload_invalid")
        if payload.get("symbol") != symbol or payload.get("currency") != "USD":
            raise SourceUnavailable("gold_api_identity_or_currency_mismatch")
        try:
            price = Decimal(str(payload.get("price")))
        except (InvalidOperation, TypeError, ValueError):
            raise SourceUnavailable("gold_api_price_invalid") from None
        if not price.is_finite() or price <= 0:
            raise SourceUnavailable("gold_api_price_invalid")
        normalized_price = float(price)
        if not math.isfinite(normalized_price) or normalized_price <= 0:
            raise SourceUnavailable("gold_api_price_invalid")

        updated = self._utc(payload.get("updatedAt"))
        now = datetime.now(timezone.utc)
        age = (now - updated).total_seconds()
        if age < -60:
            raise SourceUnavailable("gold_api_future_timestamp")
        if age > self.MAX_AGE_SECONDS:
            raise SourceUnavailable("gold_api_stale_quote")

        received_at = datetime.now(timezone.utc)
        return {
            "symbol": symbol,
            "currency": "USD",
            "price": normalized_price,
            "updatedAt": updated.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "source_ts": updated.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "received_at": received_at.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "source_id": self.SOURCE_ID,
            "source_name": "Gold API",
            "attribution_url": "https://gold-api.com",
            "unit": self.UNITS[symbol],
            "is_realtime": False,
            "refresh_interval_seconds": 30,
            "fetch_latency_ms": round((time.perf_counter() - started) * 1000, 3),
        }
