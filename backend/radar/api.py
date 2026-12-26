"""FastAPI application entry point for Radar's read-only public API."""
from __future__ import annotations

import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from radar.markets.source_gold_api import GoldApiSource, SourceUnavailable

app = FastAPI(title="Radar API", version="0.1.0")

# The provider feed refreshes about every 30 seconds. Cache only until the
# earlier of that refresh cadence or the adapter's validated freshness limit.
# Per-symbol locks coalesce concurrent requests without serializing other metals.
_GOLD_QUOTE_CACHE: dict[str, tuple[float, float, dict[str, Any]]] = {}
_GOLD_QUOTE_CACHE_LOCK = threading.Lock()
_GOLD_QUOTE_SYMBOL_LOCKS: dict[str, threading.Lock] = {}


def _cache_ttl_seconds(quote: dict[str, Any]) -> float:
    """Return a freshness-safe TTL; zero means this quote must not be cached."""
    try:
        refresh = float(quote["refresh_interval_seconds"])
        max_age = float(GoldApiSource.MAX_AGE_SECONDS)
        stamp = datetime.fromisoformat(
            str(quote["updatedAt"]).replace("Z", "+00:00")
        )
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            return 0.0
        age = (datetime.now(timezone.utc) - stamp.astimezone(timezone.utc)).total_seconds()
        ttl = min(refresh, max_age - age)
        if not (0 < ttl < float("inf")):
            return 0.0
        return ttl
    except (KeyError, TypeError, ValueError, OverflowError, AttributeError):
        return 0.0


def _cached_gold_quote(symbol: str) -> dict[str, Any]:
    """Fetch once per symbol per provider refresh window, never past quote expiry."""
    symbol = symbol.upper()
    if symbol not in GoldApiSource.UNITS:
        raise SourceUnavailable("gold_api_symbol_unsupported")

    now = time.monotonic()
    with _GOLD_QUOTE_CACHE_LOCK:
        cached = _GOLD_QUOTE_CACHE.get(symbol)
        if cached and now < cached[0]:
            expires_at, created_at, value = cached
            result = dict(value)
            result["cache_hit"] = True
            result["cache_age_seconds"] = round(now - created_at, 3)
            return result
        symbol_lock = _GOLD_QUOTE_SYMBOL_LOCKS.setdefault(symbol, threading.Lock())

    # Recheck after acquiring the per-symbol lock so concurrent callers share
    # the first validated provider response rather than issuing duplicate calls.
    with symbol_lock:
        now = time.monotonic()
        with _GOLD_QUOTE_CACHE_LOCK:
            cached = _GOLD_QUOTE_CACHE.get(symbol)
            if cached and now < cached[0]:
                expires_at, created_at, value = cached
                result = dict(value)
                result["cache_hit"] = True
                result["cache_age_seconds"] = round(now - created_at, 3)
                return result

        source = GoldApiSource()
        try:
            quote = source.fetch_spot(symbol)
        finally:
            source.close()

        result = dict(quote)
        result["cache_hit"] = False
        result["cache_age_seconds"] = 0.0
        ttl = _cache_ttl_seconds(quote)
        if ttl > 0:
            created_at = time.monotonic()
            with _GOLD_QUOTE_CACHE_LOCK:
                _GOLD_QUOTE_CACHE[symbol] = (
                    created_at + ttl,
                    created_at,
                    dict(result),
                )
        return result


@app.get("/api/v1/markets/metals/spot/{symbol}")
def get_metal_spot(symbol: str):
    """Return a validated provider quote; never expose stale/invalid values."""
    try:
        return _cached_gold_quote(symbol)
    except SourceUnavailable:
        raise HTTPException(
            status_code=503,
            detail={"code": "metal_quote_unavailable", "symbol": symbol.upper()},
        ) from None


@app.get("/health")
def health():
    return {"status": "ok", "service": "radar-api"}


# Serve the PWA and API from one origin; this avoids browser CORS/proxy setup.
_FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
app.mount("/", StaticFiles(directory=_FRONTEND_DIR, html=True), name="frontend")
