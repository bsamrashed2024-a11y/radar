"""Goldprice.dev free-tier spot-metal adapter.

Free/keyless quotes are delayed by 15 minutes, are not streaming, and require
visible provider attribution wherever prices are displayed publicly.
"""
from __future__ import annotations

import time
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

import httpx


class SourceUnavailable(RuntimeError):
    pass


class GoldPriceSource:
    SOURCE_ID = "goldprice_dev"
    BASE_URL = "https://api.goldprice.dev/v1/prices"
    DELAYED_MINUTES = 15
    MAX_COMPUTED_AGE_SECONDS = 30 * 60
    CACHE_TTL_SECONDS = 300
    SUPPORTED_UNITS = {
        "XAU": "troy_ounce",
        "XAG": "troy_ounce",
        "XPT": "troy_ounce",
        "XPD": "troy_ounce",
        "HG": "pound",
    }

    def __init__(self, client: httpx.Client | None = None, timeout: float = 12.0):
        self.client = client or httpx.Client(timeout=timeout)
        self._owns_client = client is None
        self._cache: dict[str, tuple[float, dict[str, Any]]] = {}

    def close(self) -> None:
        if self._owns_client:
            self.client.close()

    @staticmethod
    def _utc_timestamp(value: Any) -> str:
        if not isinstance(value, str) or not value.strip():
            raise SourceUnavailable("goldprice_source_timestamp_missing")
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise SourceUnavailable("goldprice_invalid_source_timestamp") from exc
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise SourceUnavailable("goldprice_naive_source_timestamp")
        return parsed.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")

    def fetch_spot(self, symbol: str) -> dict[str, Any]:
        metal = symbol.split("-", 1)[0].upper()
        expected_unit = self.SUPPORTED_UNITS.get(metal)
        if expected_unit is None or symbol != f"{metal}-USD-SPOT":
            raise SourceUnavailable(f"goldprice_unsupported_spot_symbol:{symbol}")

        cached = self._cache.get(symbol)
        if cached is not None and time.monotonic() - cached[0] < self.CACHE_TTL_SECONDS:
            # A short cache TTL must never extend the provider timestamp's
            # freshness window. Re-check age on every cache hit, not only on
            # the original network response.
            try:
                cached_source_ts = datetime.fromisoformat(
                    cached[1]["source_ts"].replace("Z", "+00:00")
                )
                cached_age = (datetime.now(timezone.utc) - cached_source_ts).total_seconds()
            except (KeyError, TypeError, ValueError):
                cached_age = self.MAX_COMPUTED_AGE_SECONDS + 1
            if -60 <= cached_age <= self.MAX_COMPUTED_AGE_SECONDS:
                return {**cached[1], "cache_hit": True}
            self._cache.pop(symbol, None)

        started = time.perf_counter()
        try:
            response = self.client.get(self.BASE_URL, params={"symbol": symbol})
            latency_ms = (time.perf_counter() - started) * 1000
            if response.status_code == 429:
                raise SourceUnavailable("goldprice_rate_limited")
            response.raise_for_status()
            payload = response.json()
        except SourceUnavailable:
            raise
        except httpx.HTTPStatusError as exc:
            raise SourceUnavailable(
                f"goldprice_request_failed:http_status_{exc.response.status_code}"
            ) from None
        except (httpx.HTTPError, ValueError) as exc:
            raise SourceUnavailable(
                f"goldprice_request_failed:{type(exc).__name__}"
            ) from None

        if not isinstance(payload, dict) or not isinstance(payload.get("symbols"), list):
            raise SourceUnavailable("goldprice_invalid_response:symbols")
        rows = payload["symbols"]
        row = next((item for item in rows if isinstance(item, dict) and item.get("symbol") == metal), None)
        if row is None:
            raise SourceUnavailable(f"goldprice_symbol_missing:{metal}")
        if row.get("contract_type") != "spot":
            raise SourceUnavailable("goldprice_contract_type_mismatch")
        if row.get("quote_currency") != "USD" or row.get("unit") != expected_unit:
            raise SourceUnavailable("goldprice_quote_unit_mismatch")
        if row.get("is_stale") is not False:
            raise SourceUnavailable("goldprice_stale_data")
        try:
            delay = int(payload.get("delayed_minutes"))
        except (TypeError, ValueError):
            raise SourceUnavailable("goldprice_delay_missing") from None
        if delay != self.DELAYED_MINUTES:
            raise SourceUnavailable("goldprice_unexpected_delay")
        try:
            price = Decimal(str(row.get("price")))
        except (InvalidOperation, TypeError, ValueError):
            raise SourceUnavailable("goldprice_invalid_price") from None
        if not price.is_finite() or price <= 0:
            raise SourceUnavailable("goldprice_invalid_price")

        source_ts = self._utc_timestamp(row.get("computed_at"))
        source_time = datetime.fromisoformat(source_ts.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        source_age = (now - source_time).total_seconds()
        if source_age < -60:
            raise SourceUnavailable("goldprice_future_source_timestamp")
        if source_age > self.MAX_COMPUTED_AGE_SECONDS:
            raise SourceUnavailable("goldprice_stale_data")
        received_at = now.isoformat(timespec="milliseconds").replace("+00:00", "Z")
        result = {
            "source_id": self.SOURCE_ID,
            "origin": "LIVE",
            "symbol": symbol,
            "price": float(price),
            "source_ts": source_ts,
            "received_at": received_at,
            "fetch_latency_ms": round(latency_ms, 3),
            "is_realtime": False,
            "is_revised": False,
            "is_derived": False,
            "delayed_minutes": delay,
            "provider": "Goldprice.dev free/keyless spot feed; delayed 15 minutes",
            "attribution_url": "https://goldprice.dev",
        }
        self._cache[symbol] = (time.monotonic(), result)
        return {**result, "cache_hit": False}
