"""Market collection engine and explicit polling scheduler."""
from __future__ import annotations

import threading
import time
from datetime import datetime, timezone

from radar.markets.instrument_registry import InstrumentRegistry
from radar.markets.market_data_repo import MarketDataRepo, now_utc
from radar.markets.market_health import MarketHealth
from radar.markets.source_yahoo import YahooSource, SourceUnavailable as YahooUnavailable
from radar.markets.source_fred import FredSource, SourceUnavailable as FredUnavailable
from radar.markets.source_eia import EiaSource, SourceUnavailable as EiaUnavailable


class MarketEngine:
    """Collects external observations; analysis and recommendations are out of scope."""

    def __init__(self, conn, *, registry=None, yahoo=None, fred=None, eia=None):
        self.conn = conn
        self.registry = registry or InstrumentRegistry()
        self.repo = MarketDataRepo(conn)
        self.health = MarketHealth(conn)
        self.yahoo = yahoo or YahooSource()
        self.fred = fred or FredSource()
        self.eia = eia or EiaSource()

    def close(self):
        for source in (self.yahoo, self.fred, self.eia):
            close = getattr(source, "close", None)
            if close:
                close()

    @staticmethod
    def _status_for_error(error: Exception) -> str:
        message = str(error).lower()
        if "rate_limited" in message or "429" in message:
            return "rate_limited"
        if "geo_block" in message or "451" in message or "403" in message:
            return "geo_blocked"
        if "api_key_missing" in message or "mapping_required" in message:
            return "needs_adapter"
        return "degraded"

    def run_once(self, *, yahoo_interval: str = "1d", yahoo_range: str = "1mo") -> dict:
        started = now_utc()
        self.repo.sync_registry(self.registry)
        totals = {"instruments_seen": 0, "quotes_written": 0, "ohlcv_written": 0,
                  "macro_written": 0, "failures": 0, "sources": {}}
        for instrument in self.registry.all():
            totals["instruments_seen"] += 1
            source_id = instrument.source_id
            try:
                if source_id == "yahoo_finance":
                    data = self.yahoo.fetch_chart(instrument.source_symbol,
                                                  interval=yahoo_interval, range_=yahoo_range)
                    if not data.get("source_ts"):
                        raise ValueError("provider_source_timestamp_missing")
                    quote = {
                        "source_id": source_id, "source_ts": data["source_ts"],
                        "received_at": data["received_at"], "price": data["price"],
                        "fetch_latency_ms": data["fetch_latency_ms"],
                        "is_realtime": False, "is_derived": False,
                        "source_reliability": instrument.reliability,
                    }
                    self.repo.save_quote(instrument.id, quote)
                    totals["quotes_written"] += 1
                    for candle in data["candles"]:
                        self.repo.save_ohlcv(instrument.id, source_id, yahoo_interval,
                                             candle, received_at=data["received_at"],
                                             fetch_latency_ms=data["fetch_latency_ms"],
                                             source_reliability=instrument.reliability)
                        totals["ohlcv_written"] += 1
                elif source_id == "fred":
                    data = self.fred.fetch_observations(instrument.source_symbol)
                    for obs in data["observations"]:
                        self.repo.save_macro_observation(
                            instrument.id, source_id, "economic", obs,
                            unit=instrument.unit, source_reliability=instrument.reliability)
                        totals["macro_written"] += 1
                elif source_id == "eia":
                    data = self.eia.fetch_series(instrument.source_symbol)
                    category = "inventory" if instrument.instrument_type == "inventory" else "production"
                    for obs in data["observations"]:
                        self.repo.save_macro_observation(
                            instrument.id, source_id, category, obs,
                            unit=instrument.unit, source_reliability=instrument.reliability)
                        totals["macro_written"] += 1
                else:
                    raise RuntimeError(f"adapter_required:{source_id}")
                self.repo.set_source_status(source_id, "ok")
                totals["sources"][source_id] = "ok"
            except (YahooUnavailable, FredUnavailable, EiaUnavailable, ValueError, RuntimeError) as exc:
                status = self._status_for_error(exc)
                self.repo.set_source_status(source_id, status, error=str(exc))
                self.repo.log_ingestion(
                    source_id=source_id, instrument_id=instrument.id,
                    operation="collect", status="failed", started_at=started,
                    error_code=status, error_message=str(exc))
                totals["failures"] += 1
                totals["sources"][source_id] = status
            # Metrics are recomputed from persistent quote+OHLCV samples.
            self.health.update_metrics(source_id, instrument.id)
        return totals


class MarketScheduler:
    """Polling scheduler; continuous mode means repeated polling, not guaranteed live data."""

    VALID_MODES = {"batch", "periodic", "continuous"}

    def __init__(self, engine: MarketEngine, *, mode: str = "batch", interval_seconds: int = 300):
        if mode not in self.VALID_MODES:
            raise ValueError("invalid_market_run_mode")
        if interval_seconds < 30:
            raise ValueError("interval_seconds_must_be_at_least_30")
        self.engine = engine
        self.mode = mode
        self.interval_seconds = interval_seconds
        self._stop = threading.Event()

    def run(self) -> list[dict]:
        if self.mode == "batch":
            return [self.engine.run_once()]
        results = []
        while not self._stop.is_set():
            results.append(self.engine.run_once())
            if self._stop.wait(self.interval_seconds):
                break
        return results

    def stop(self) -> None:
        self._stop.set()
