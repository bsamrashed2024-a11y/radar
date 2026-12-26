"""Market collection engine and explicit polling scheduler."""
from __future__ import annotations

import threading
from collections import deque
from radar.markets.instrument_registry import InstrumentRegistry
from radar.markets.market_data_repo import MarketDataRepo, now_utc
from radar.markets.market_health import MarketHealth
from radar.markets.source_yahoo import YahooSource, SourceUnavailable as YahooUnavailable
from radar.markets.source_fred import FredSource, SourceUnavailable as FredUnavailable
from radar.markets.source_eia import EiaSource, SourceUnavailable as EiaUnavailable
from radar.markets.source_goldprice import GoldPriceSource, SourceUnavailable as GoldPriceUnavailable
from radar.markets.source_metalcharts import MetalChartsSource, SourceUnavailable as MetalChartsUnavailable


class MarketEngine:
    """Collects external observations; analysis and recommendations are out of scope."""

    def __init__(self, conn, *, registry=None, yahoo=None, fred=None, eia=None, goldprice=None, metalcharts=None):
        self.conn = conn
        self.registry = registry or InstrumentRegistry()
        self.repo = MarketDataRepo(conn)
        self.health = MarketHealth(conn)
        self.yahoo = yahoo or YahooSource()
        self.fred = fred or FredSource()
        self.eia = eia or EiaSource()
        self.goldprice = goldprice or GoldPriceSource()
        self.metalcharts = metalcharts or MetalChartsSource()

    def close(self):
        for source in (self.yahoo, self.fred, self.eia, self.goldprice, self.metalcharts):
            close = getattr(source, "close", None)
            if close:
                close()

    @staticmethod
    def _status_for_error(error: Exception) -> str:
        message = str(error).lower()
        if "rate_limited" in message or "429" in message:
            return "rate_limited"
        if "geo_block" in message or "451" in message:
            return "geo_blocked"
        if "403" in message or "access_denied" in message:
            return "access_denied"
        if "api_key_missing" in message:
            return "credentials_missing"
        if "mapping_required" in message or "adapter_required" in message:
            return "needs_adapter"
        return "degraded"

    def run_once(self, *, yahoo_interval: str = "1d", yahoo_range: str = "1mo") -> dict:
        self.repo.sync_registry(self.registry)
        totals = {"instruments_seen": 0, "quotes_written": 0, "ohlcv_written": 0,
                  "macro_written": 0, "failures": 0, "skipped": 0, "sources": {}}
        source_outcomes: dict[str, str] = {}
        source_errors: dict[str, str] = {}
        blocked_sources: dict[str, str] = {}
        for instrument in self.registry.all():
            totals["instruments_seen"] += 1
            if instrument.coverage_status == "DISABLED":
                continue
            if instrument.coverage_status == "ADAPTER_REQUIRED":
                self.repo.log_ingestion(
                    source_id=instrument.source_id, instrument_id=instrument.id,
                    operation="collect", status="skipped", started_at=now_utc(),
                    error_code="needs_adapter",
                    error_message=f"adapter_required:{instrument.source_symbol}",
                )
                totals["skipped"] += 1
                continue
            source_id = instrument.source_id
            if source_id in blocked_sources:
                self.repo.log_ingestion(
                    source_id=source_id, instrument_id=instrument.id,
                    operation="collect", status="skipped", started_at=now_utc(),
                    error_code=blocked_sources[source_id],
                    error_message=source_errors.get(source_id),
                )
                totals["skipped"] += 1
                continue
            started = now_utc()
            received = 0
            written = 0
            fetch_latency_ms = None
            try:
                if source_id == "yahoo_finance":
                    data = self.yahoo.fetch_chart(instrument.source_symbol,
                                                  interval=yahoo_interval, range_=yahoo_range)
                    fetch_latency_ms = data.get("fetch_latency_ms")
                    if not data.get("source_ts"):
                        raise ValueError("provider_source_timestamp_missing")
                    quote = {
                        "source_id": source_id, "source_ts": data["source_ts"],
                        "received_at": data["received_at"], "price": data["price"],
                        "fetch_latency_ms": data["fetch_latency_ms"],
                        "is_realtime": False, "is_derived": False,
                        "source_reliability": instrument.reliability,
                    }
                    self.repo.save_quote(
                        instrument.id, quote,
                        origin=data.get("origin", "ADAPTER_REQUIRED"),
                    )
                    totals["quotes_written"] += 1
                    received += 1
                    written += 1
                    for candle in data["candles"]:
                        self.repo.save_ohlcv(instrument.id, source_id, yahoo_interval,
                                             candle, received_at=data["received_at"],
                                             fetch_latency_ms=data["fetch_latency_ms"],
                                             source_reliability=instrument.reliability)
                        totals["ohlcv_written"] += 1
                        received += 1
                        written += 1
                elif source_id == "metalcharts":
                    data = self.metalcharts.fetch_spot(instrument.source_symbol)
                    if not data.get("source_ts") or not data.get("received_at"):
                        raise ValueError("provider_source_timestamp_missing")
                    fetch_latency_ms = data.get("fetch_latency_ms")
                    self.repo.save_quote(instrument.id, {
                        "source_id": source_id, "source_ts": data["source_ts"],
                        "received_at": data["received_at"], "price": data["price"],
                        "fetch_latency_ms": fetch_latency_ms, "is_realtime": False,
                        "is_revised": False, "is_derived": False,
                        "source_reliability": instrument.reliability,
                    }, origin=data.get("origin", "ADAPTER_REQUIRED"))
                    totals["quotes_written"] += 1
                    received += 1
                    written += 1
                elif source_id == "goldprice_dev":
                    data = self.goldprice.fetch_spot(instrument.source_symbol)
                    if data.get("cache_hit"):
                        self.repo.log_ingestion(
                            source_id=source_id, instrument_id=instrument.id,
                            operation="collect", status="skipped", started_at=started,
                            error_code="provider_cache_hit",
                            error_message="cached provider response not re-persisted",
                        )
                        totals["skipped"] += 1
                        continue
                    if not data.get("source_ts") or not data.get("received_at"):
                        raise ValueError("provider_source_timestamp_missing")
                    fetch_latency_ms = data.get("fetch_latency_ms")
                    self.repo.save_quote(instrument.id, {
                        "source_id": source_id,
                        "source_ts": data["source_ts"],
                        "received_at": data["received_at"],
                        "price": data["price"],
                        "fetch_latency_ms": fetch_latency_ms,
                        "is_realtime": False,
                        "is_revised": False,
                        "is_derived": False,
                        "source_reliability": instrument.reliability,
                    }, origin=data.get("origin", "ADAPTER_REQUIRED"))
                    totals["quotes_written"] += 1
                    received += 1
                    written += 1
                elif source_id == "fred":
                    latest_vintage = self.repo.latest_macro_vintage(instrument.id, source_id)
                    data = self.fred.fetch_observations(
                        instrument.source_symbol, include_vintages=True,
                        vintage_start=latest_vintage,
                    )
                    fetch_latency_ms = data.get("fetch_latency_ms")
                    received = len(data["observations"])
                    for obs in data["observations"]:
                        self.repo.save_macro_observation(
                            instrument.id, source_id, "economic", obs,
                            unit=instrument.unit, source_reliability=instrument.reliability)
                        totals["macro_written"] += 1
                        written += 1
                elif source_id == "eia":
                    data = self.eia.fetch_series(instrument.source_symbol)
                    fetch_latency_ms = data.get("fetch_latency_ms")
                    received = len(data["observations"])
                    category = {"inventory": "inventory", "production": "production"}.get(instrument.instrument_type, "other")
                    for obs in data["observations"]:
                        self.repo.save_macro_observation(
                            instrument.id, source_id, category, obs,
                            unit=instrument.unit, source_reliability=instrument.reliability)
                        totals["macro_written"] += 1
                        written += 1
                else:
                    raise RuntimeError(f"adapter_required:{source_id}")
                # A later success must not erase an earlier failure for the same source.
                source_outcomes.setdefault(source_id, "ok")
                self.repo.log_ingestion(
                    source_id=source_id, instrument_id=instrument.id,
                    operation="collect", status="success", started_at=started,
                    records_received=received, records_written=written,
                    details={"fetch_latency_ms": fetch_latency_ms}
                    if fetch_latency_ms is not None else None)
            except (YahooUnavailable, FredUnavailable, EiaUnavailable, GoldPriceUnavailable, MetalChartsUnavailable, ValueError, RuntimeError) as exc:
                status = self._status_for_error(exc)
                source_outcomes[source_id] = status
                source_errors[source_id] = str(exc)
                if status in {"rate_limited", "geo_blocked", "access_denied", "credentials_missing", "needs_adapter"}:
                    blocked_sources[source_id] = status
                self.repo.log_ingestion(
                    source_id=source_id, instrument_id=instrument.id,
                    operation="collect", status="failed", started_at=started,
                    records_received=received, records_written=written,
                    error_code=status, error_message=str(exc))
                totals["failures"] += 1
            self.health.update_metrics(source_id, instrument.id)

        # Status is source-level, while latency/age metrics remain instrument-level.
        for source_id, status in source_outcomes.items():
            self.repo.set_source_status(source_id, status, error=source_errors.get(source_id))
        totals["sources"] = dict(source_outcomes)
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
        # Keep bounded history so a long-running scheduler cannot grow memory forever.
        results = deque(maxlen=100)
        while not self._stop.is_set():
            results.append(self.engine.run_once())
            if self._stop.wait(self.interval_seconds):
                break
        return list(results)

    def stop(self) -> None:
        self._stop.set()
