"""FastAPI application entry point for Radar's read-only public API."""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from radar.markets.source_gold_api import GoldApiSource, SourceUnavailable

app = FastAPI(title="Radar API", version="0.1.0")


@app.get("/api/v1/markets/metals/spot/{symbol}")
def get_metal_spot(symbol: str):
    """Return a validated provider quote; never expose stale/invalid values."""
    source = GoldApiSource()
    try:
        try:
            return source.fetch_spot(symbol)
        except SourceUnavailable:
            raise HTTPException(
                status_code=503,
                detail={"code": "metal_quote_unavailable", "symbol": symbol.upper()},
            ) from None
    finally:
        source.close()


@app.get("/health")
def health():
    return {"status": "ok", "service": "radar-api"}


# Serve the PWA and API from one origin; this avoids browser CORS/proxy setup.
_FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
app.mount("/", StaticFiles(directory=_FRONTEND_DIR, html=True), name="frontend")
