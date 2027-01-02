"""FastAPI application entry point for Radar's read-only public API."""
from __future__ import annotations

import logging
import os
import re
import sqlite3
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from radar.ai.auth import AIAuthError, verify_ai_read_authorization
from radar.ai.context import RadarAIContextError, ReadToolRequest
from radar.ai.evidence_store import AIEvidenceReadService
from radar.ai.registry import build_read_only_registry
from radar.alerts.read_service import AlertHistoryReadService
from radar.b01.read_service import B01ReadRejected, B01ReadService
from radar.db.connection import DEFAULT_DB_PATH, open_connection
from radar.markets.market_data_repo import MarketDataRepo
from radar.markets.source_gold_api import GoldApiSource, SourceUnavailable
from radar.markets.source_goldprice import GoldPriceSource
from radar.markets.source_metalcharts import MetalChartsSource
from radar.quality.external_origin import ExternalDataGate, ExternalDataViolation
from radar.quality.repositories.source_status_repo import SourceStatusRepo

app = FastAPI(title="Radar API", version="0.1.0")
logger = logging.getLogger("radar.api")

# Cross-origin access is disabled unless an explicit origin allowlist is configured.
# Credentials are never enabled; the public read API exposes GET only.
_CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("RADAR_CORS_ORIGINS", "").split(",")
    if origin.strip()
]
if _CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=_CORS_ORIGINS,
        allow_credentials=False,
        allow_methods=["GET", "HEAD", "OPTIONS", "POST"],
        allow_headers=["Accept", "Authorization", "Content-Type", "X-Request-ID"],
        expose_headers=["X-Request-ID"],
    )

_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


@app.middleware("http")
async def request_audit_middleware(request: Request, call_next):
    supplied_id = request.headers.get("x-request-id", "")
    request_id = supplied_id if _REQUEST_ID_RE.fullmatch(supplied_id) else uuid.uuid4().hex
    started = time.monotonic()
    try:
        response = await call_next(request)
    except Exception as exc:
        logger.error(
            "request_failed request_id=%s method=%s path=%s error_type=%s",
            request_id, request.method, request.url.path, type(exc).__name__,
        )
        raise
    duration_ms = round((time.monotonic() - started) * 1000, 2)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "request_completed request_id=%s method=%s path=%s status=%s duration_ms=%s",
        request_id, request.method, request.url.path, response.status_code, duration_ms,
    )
    return response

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

# --- B01 read-only API boundary (additive) ---
def _open_b01_connection() -> sqlite3.Connection:
    return open_connection(os.getenv("RADAR_DB_PATH") or DEFAULT_DB_PATH)


def _b01_envelope(result: dict[str, Any], *, kind: str) -> dict[str, Any]:
    return {
        "kind": kind,
        "contract_version": result.get("read_contract_version", B01ReadService.CONTRACT_VERSION),
        "source": result.get("source_id"),
        "market_id": result.get("market_id"),
        "observed_at": result.get("source_ts") or result.get("as_of"),
        "received_at": result.get("received_at"),
        "data_state": result.get("data_state"),
        "integrity": result.get("integrity_status", result.get("historical_integrity_status")),
        "freshness": result.get("freshness", "UNASSESSED"),
        "capability": {
            "origin_eligible": result.get("origin_eligible", False),
            "production_eligible": False,
            "continuity_verified": result.get("continuity_verified", False),
        },
        "observation": result,
    }


def _b01_read_error(exc: B01ReadRejected, **identity: str) -> HTTPException:
    return HTTPException(status_code=400, detail={"code": str(exc), **identity})


@app.get("/api/v1/b01/liquidity/latest")
def b01_liquidity_latest(market_id: str, source_id: str):
    conn = None
    try:
        conn = _open_b01_connection()
        row = B01ReadService(conn).latest_orderbook(market_id=market_id, source_id=source_id)
        if row is None:
            raise HTTPException(status_code=404, detail={
                "code": "b01_orderbook_not_found", "market_id": market_id, "source_id": source_id})
        return _b01_envelope(row, kind="orderbook_latest")
    except B01ReadRejected as exc:
        raise _b01_read_error(exc, market_id=market_id, source_id=source_id) from None
    except sqlite3.Error:
        raise HTTPException(status_code=503, detail={"code": "b01_storage_unavailable"}) from None
    finally:
        if conn is not None:
            conn.close()


@app.get("/api/v1/b01/liquidity/history")
def b01_liquidity_history(observation_id: str, market_id: str, source_id: str):
    conn = None
    try:
        conn = _open_b01_connection()
        row = B01ReadService(conn).historical_orderbook(
            observation_id=observation_id, market_id=market_id, source_id=source_id)
        if row is None:
            raise HTTPException(status_code=404, detail={
                "code": "b01_orderbook_not_found", "market_id": market_id, "source_id": source_id})
        return _b01_envelope(row, kind="orderbook_history")
    except B01ReadRejected as exc:
        raise _b01_read_error(exc, market_id=market_id, source_id=source_id) from None
    except sqlite3.Error:
        raise HTTPException(status_code=503, detail={"code": "b01_storage_unavailable"}) from None
    finally:
        if conn is not None:
            conn.close()


@app.get("/api/v1/b01/derivatives/latest")
def b01_derivatives_latest(metric: str, market_id: str, source_id: str):
    conn = None
    try:
        conn = _open_b01_connection()
        row = B01ReadService(conn).latest_derivative(
            metric=metric, market_id=market_id, source_id=source_id)
        if row is None:
            raise HTTPException(status_code=404, detail={
                "code": "b01_derivative_not_found", "metric": metric,
                "market_id": market_id, "source_id": source_id})
        return _b01_envelope(row, kind=f"derivative_latest:{metric}")
    except B01ReadRejected as exc:
        raise _b01_read_error(exc, metric=metric, market_id=market_id, source_id=source_id) from None
    except sqlite3.Error:
        raise HTTPException(status_code=503, detail={"code": "b01_storage_unavailable"}) from None
    finally:
        if conn is not None:
            conn.close()


@app.get("/api/v1/b01/derivatives/history")
def b01_derivatives_history(metric: str, observation_id: str, market_id: str, source_id: str):
    conn = None
    try:
        conn = _open_b01_connection()
        row = B01ReadService(conn).historical_derivative(
            metric=metric, observation_id=observation_id, market_id=market_id, source_id=source_id)
        if row is None:
            raise HTTPException(status_code=404, detail={
                "code": "b01_derivative_not_found", "metric": metric,
                "market_id": market_id, "source_id": source_id})
        return _b01_envelope(row, kind=f"derivative_history:{metric}")
    except B01ReadRejected as exc:
        raise _b01_read_error(exc, metric=metric, market_id=market_id, source_id=source_id) from None
    except sqlite3.Error:
        raise HTTPException(status_code=503, detail={"code": "b01_storage_unavailable"}) from None
    finally:
        if conn is not None:
            conn.close()


@app.get("/api/v1/b01/liquidations/history")
def b01_liquidation_history(event_id: str, market_id: str, source_id: str):
    conn = None
    try:
        conn = _open_b01_connection()
        row = B01ReadService(conn).historical_liquidation(
            event_id=event_id, market_id=market_id, source_id=source_id)
        if row is None:
            raise HTTPException(status_code=404, detail={
                "code": "b01_liquidation_not_found", "market_id": market_id, "source_id": source_id})
        return _b01_envelope(row, kind="liquidation_history")
    except B01ReadRejected as exc:
        raise _b01_read_error(exc, event_id=event_id, market_id=market_id, source_id=source_id) from None
    except sqlite3.Error:
        raise HTTPException(status_code=503, detail={"code": "b01_storage_unavailable"}) from None
    finally:
        if conn is not None:
            conn.close()


def _open_ai_connection() -> sqlite3.Connection:
    return open_connection(os.getenv("RADAR_DB_PATH") or DEFAULT_DB_PATH)


@app.post("/api/v1/ai/tools/{tool_name}")
def invoke_ai_read_tool(
    tool_name: str,
    arguments: dict[str, Any],
    authorization: str | None = Header(default=None),
    request: Request = None,
):
    """Invoke one allowlisted read tool; no model, write action or provider call."""
    try:
        verify_ai_read_authorization(
            authorization, os.getenv("RADAR_AI_READ_TOKEN")
        )
    except AIAuthError as exc:
        status = 503 if exc.service_unavailable else 401
        raise HTTPException(status_code=status, detail={"code": exc.code}) from None

    if request is not None:
        content_length = request.headers.get("content-length")
        if content_length and content_length.isdigit() and int(content_length) > 16384:
            raise HTTPException(status_code=413, detail={"code": "ai_tool_request_too_large"})

    conn = None
    try:
        conn = _open_ai_connection()
        registry = build_read_only_registry(
            b01_service=B01ReadService(conn),
            source_status_repository=SourceStatusRepo(conn),
            alert_history_service=AlertHistoryReadService(conn),
            ai_evidence_read_service=AIEvidenceReadService(conn),
        )
        return registry.invoke(ReadToolRequest(tool_name, arguments))
    except RadarAIContextError as exc:
        raise HTTPException(status_code=400, detail={"code": str(exc)}) from None
    except sqlite3.Error:
        raise HTTPException(status_code=503, detail={"code": "ai_read_storage_unavailable"}) from None
    finally:
        if conn is not None:
            conn.close()


@app.get("/health")
def health():
    return {"status": "ok", "service": "radar-api"}

@app.get("/health/ready")
def health_ready():
    """Readiness probe: require an existing migrated SQLite database."""
    db_path = Path(os.getenv("RADAR_DB_PATH") or DEFAULT_DB_PATH)
    if not db_path.is_file():
        raise HTTPException(status_code=503, detail={"code": "database_not_ready"})
    conn = None
    try:
        conn = open_connection(db_path)
        version_row = conn.execute("SELECT MAX(version) FROM schema_version").fetchone()
        if version_row is None or version_row[0] is None:
            raise HTTPException(status_code=503, detail={"code": "schema_not_ready"})
        conn.execute("SELECT 1").fetchone()
        return {
            "status": "ready",
            "service": "radar-api",
            "database": "ok",
            "schema_version": int(version_row[0]),
        }
    except sqlite3.Error:
        raise HTTPException(status_code=503, detail={"code": "database_not_ready"}) from None
    finally:
        if conn is not None:
            conn.close()



# Serve the PWA and API from one origin; this avoids browser CORS/proxy setup.
_FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
app.mount("/", StaticFiles(directory=_FRONTEND_DIR, html=True), name="frontend")
