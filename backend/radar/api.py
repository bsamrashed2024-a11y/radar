"""FastAPI application entry point for Radar's read-only public API."""
from __future__ import annotations

import os
import sqlite3
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from radar.db.connection import DEFAULT_DB_PATH, open_connection
from radar.markets.market_data_repo import MarketDataRepo
from radar.markets.source_gold_api import GoldApiSource, SourceUnavailable
from radar.markets.source_goldprice import GoldPriceSource
from radar.markets.source_metalcharts import MetalChartsSource
from radar.quality.external_origin import ExternalDataGate, ExternalDataViolation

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




# Provider-specific maximum quote ages are explicit adapter contracts.
# LIVE means validated provider provenance, not tick-by-tick streaming.
_EXTERNAL_QUOTE_MAX_AGE_SECONDS = {
    "metalcharts": MetalChartsSource.MAX_SOURCE_AGE_SECONDS,
    "goldprice_dev": GoldPriceSource.MAX_COMPUTED_AGE_SECONDS,
}


def _open_external_quote_connection() -> sqlite3.Connection:
    return open_connection(os.getenv("RADAR_DB_PATH") or DEFAULT_DB_PATH)


@app.get("/api/v1/markets/external/quotes/{instrument_id}")
def get_external_quote(instrument_id: str):
    """Expose the newest external quote only after the independent M-01 gate."""
    conn = None
    try:
        conn = _open_external_quote_connection()
        quote = MarketDataRepo(conn).latest_quote(instrument_id)
        if quote is None:
            raise HTTPException(status_code=404, detail={
                "code": "external_quote_not_found", "instrument_id": instrument_id
            })
        max_age = _EXTERNAL_QUOTE_MAX_AGE_SECONDS.get(quote["source_id"])
        if max_age is None:
            raise ExternalDataViolation("external_freshness_limit_missing")
        valid = ExternalDataGate().validate_quote(
            conn,
            instrument_id=quote["instrument_id"],
            source_id=quote["source_id"],
            origin=quote["origin"],
            source_ts=quote["source_ts"],
            received_at=quote["received_at"],
            price=quote["price"],
            max_age_seconds=max_age,
            source_reliability=quote["source_reliability"],
            bid=quote["bid"],
            ask=quote["ask"],
        )
        return {
            "instrument_id": valid["instrument_id"], "symbol": quote["symbol"],
            "name": quote["name"], "price": valid["price"], "unit": quote["unit"],
            "quote_currency": quote["quote_currency"], "source_id": valid["source_id"],
            "origin": valid["origin"], "freshness": valid["freshness"],
            "source_ts": valid["source_ts"], "received_at": valid["received_at"],
            "current_age_seconds": valid["current_age_seconds"],
            "max_age_seconds": valid["max_age_seconds"],
            "source_reliability": valid["source_reliability"],
            "bid": valid["bid"], "ask": valid["ask"],
        }
    except ExternalDataViolation:
        raise HTTPException(status_code=503, detail={
            "code": "external_quote_unavailable", "instrument_id": instrument_id
        }) from None
    except sqlite3.Error:
        raise HTTPException(status_code=503, detail={
            "code": "external_quote_storage_unavailable", "instrument_id": instrument_id
        }) from None
    finally:
        if conn is not None:
            conn.close()

@app.get("/health")
def health():
    return {"status": "ok", "service": "radar-api"}


# Serve the PWA and API from one origin; this avoids browser CORS/proxy setup.
_FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
app.mount("/", StaticFiles(directory=_FRONTEND_DIR, html=True), name="frontend")
