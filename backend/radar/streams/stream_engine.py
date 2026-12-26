"""Coordinated polling, queue, health, and SQLite write lifecycle."""
from __future__ import annotations

import asyncio
import json
import logging
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable

from radar.connectors.connector_writer import ConnectorWriter
from radar.connectors.registry import Registry
from radar.db.connection import open_connection
from radar.connectors.markets_writer import resolve_exchange_id
from radar.quality.origin import DataGate
from radar.quality.repositories.data_quality_repo import DataQualityRepo
from radar.streams.buffer import BufferItem, MarketDataBuffer
from radar.streams.latency_tracker import LatencyTracker
from radar.streams.market_stream import MarketStream, TickerNormalizer
from radar.streams.polling_scheduler import PollingScheduler
from radar.streams.rate_limiter import RateLimiter
from radar.streams.stale_data_detector import StaleDataDetector
from radar.streams.stream_health import StreamHealth
from radar.streams.subscription_manager import SubscriptionManager
from radar.streams.websocket_adapters import build_websocket_adapters

logger = logging.getLogger(__name__)


class WriteWorker:
    """Single-thread SQLite writer; connection lifecycle stays in its thread."""

    def __init__(
        self, *, buffer: MarketDataBuffer, db_path: str | Path,
        connection_factory: Callable[[str | Path], sqlite3.Connection] = open_connection,
        writer_factory: Callable[[sqlite3.Connection], ConnectorWriter] | None = None,
        origin: str = "ADAPTER_REQUIRED", state: str = "PARTIAL", max_retries: int = 3,
    ):
        self.buffer = buffer
        self.db_path = str(db_path)
        self.connection_factory = connection_factory
        self.writer_factory = writer_factory or (
            lambda connection: ConnectorWriter(connection, DataGate())
        )
        self.origin = origin
        self.state = state
        self.max_retries = max_retries
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="radar-sqlite-writer")
        self._connection: sqlite3.Connection | None = None
        self._writer: ConnectorWriter | None = None
        self._task: asyncio.Task | None = None
        self._stopping = asyncio.Event()
        self._closed = False

    def start(self) -> None:
        if self._closed:
            raise RuntimeError("write_worker_closed")
        if self._task is None or self._task.done():
            self._stopping.clear()
            self._task = asyncio.create_task(self._run(), name="radar-write-worker")

    def _writer_for_thread(self) -> ConnectorWriter:
        if self._writer is None:
            self._connection = self.connection_factory(self.db_path)
            self._writer = self.writer_factory(self._connection)
        return self._writer

    def _write_ticker_with_sample_atomic(self, item: BufferItem) -> None:
        raw_sample = item.raw_sample
        if not isinstance(raw_sample, dict) or not raw_sample:
            raise ValueError("raw_sample_must_be_nonempty_dict")
        writer = self._writer_for_thread()
        connection = writer.conn
        connection.execute("BEGIN IMMEDIATE")
        try:
            # Persisting a market row is not a health probe. Only the
            # health/probe path may update source_status.
            writer.write_ticker_in_transaction(
                source_id=item.source_id, origin=self.origin, state=self.state,
                market_id=item.market_id, row=item.payload,
            )
            DataQualityRepo(connection).write(
                source_id=item.source_id, metric="ticker_raw_sample", value=1.0,
                ts_utc=item.payload["ts_utc"],
                notes=json.dumps({
                    "market_id": item.market_id,
                    "symbol": item.symbol,
                    "source_ts": item.source_ts,
                    "raw": raw_sample,
                }, ensure_ascii=False, separators=(",", ":")),
            )
            connection.execute("COMMIT")
        except Exception:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise

    def _write_item(self, item: BufferItem) -> None:
        writer = self._writer_for_thread()
        if item.data_type == "ticker":
            self._write_ticker_with_sample_atomic(item)
        elif item.data_type == "trade":
            writer.write_trades(
                source_id=item.source_id, origin=self.origin, state=self.state,
                market_id=item.market_id, rows=[item.payload],
            )
        elif item.data_type == "ohlcv":
            writer.write_ohlcv(
                source_id=item.source_id, origin=self.origin, state=self.state,
                market_id=item.market_id, timeframe=item.payload["timeframe"],
                rows=[item.payload],
            )
        elif item.data_type == "orderbook":
            writer.write_orderbook(
                source_id=item.source_id, origin=self.origin, state=self.state,
                market_id=item.market_id, row=item.payload,
            )
        else:
            raise ValueError(f"unsupported_data_type:{item.data_type}")

    def _close_connection(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None
            self._writer = None

    async def _run(self) -> None:
        loop = asyncio.get_running_loop()
        while True:
            if self._stopping.is_set() and self.buffer.empty():
                return
            try:
                item = await asyncio.wait_for(self.buffer.get_any(), timeout=0.1)
            except asyncio.TimeoutError:
                continue
            try:
                # This executor has one worker, so creation, use, and close of
                # the SQLite connection all occur on the same thread.
                await loop.run_in_executor(self.executor, self._write_item, item)
            except Exception as exc:
                logger.exception("market data persistence failed for %s", item.data_type)
                await item.nack(f"{type(exc).__name__}: {exc}", max_retries=self.max_retries)
            else:
                await item.ack()

    async def stop(self) -> None:
        if self._closed:
            return
        if self._task is None and not self.buffer.empty():
            self.start()
        if self._task is not None:
            await self.buffer.join()
            self._stopping.set()
            await self._task
            self._task = None
        loop = asyncio.get_running_loop()
        # All submitted writes have completed before closing on the worker thread.
        await loop.run_in_executor(self.executor, self._close_connection)
        self.executor.shutdown(wait=True)
        self._closed = True


class StreamEngine:
    """Owns subscriptions and schedules REST polling without claiming WS-live."""

    def __init__(
        self, *, connectors: dict[str, object] | None = None,
        buffer: MarketDataBuffer | None = None,
        rate_limiter: RateLimiter | None = None,
        stale_detector: StaleDataDetector | None = None,
        db_path: str | Path | None = None,
        market_resolver: Callable[[str, str], str | None] | None = None,
        poll_interval: float = 5.0, websocket_enabled: bool = True,
        websocket_adapters: dict[str, object] | None = None,
        reconnect_min_seconds: float = 1.0, reconnect_max_seconds: float = 30.0,
        origin: str = "ADAPTER_REQUIRED", state: str = "PARTIAL",
    ):
        if poll_interval <= 0:
            raise ValueError("poll_interval must be positive")
        registry = Registry() if connectors is None else None
        self.connectors = connectors if connectors is not None else {
            exchange_id: registry.create(exchange_id) for exchange_id in registry.list_registered()
        }
        self.buffer = buffer or MarketDataBuffer()
        self.rate_limiter = rate_limiter or RateLimiter()
        self.stale_detector = stale_detector or StaleDataDetector()
        self.poll_interval = poll_interval
        self.websocket_adapters = websocket_adapters if websocket_adapters is not None else (build_websocket_adapters() if websocket_enabled else {})
        self.reconnect_min_seconds = reconnect_min_seconds
        self.reconnect_max_seconds = reconnect_max_seconds
        if reconnect_min_seconds <= 0 or reconnect_max_seconds < reconnect_min_seconds:
            raise ValueError("invalid_websocket_reconnect_backoff")
        self._ws_stop = asyncio.Event()
        self._ws_tasks: dict[tuple[str, str], asyncio.Task] = {}
        self._ws_active: set[tuple[str, str]] = set()
        self.db_path = str(db_path) if db_path else None
        self.market_resolver = market_resolver or (
            self._resolve_registered_market if self.db_path else None
        )
        self.normalizer = TickerNormalizer()
        self.streams = {
            exchange_id: MarketStream(
                exchange_id=exchange_id, connector=connector,
                buffer=self.buffer, normalizer=self.normalizer,
                stale_detector=self.stale_detector,
            )
            for exchange_id, connector in self.connectors.items()
        }
        self.subscriptions = SubscriptionManager()
        self.health = StreamHealth()
        self.latency = LatencyTracker()
        self.scheduler = PollingScheduler(rate_limiter=self.rate_limiter)
        self.worker = (
            WriteWorker(
                buffer=self.buffer, db_path=db_path,
                origin=origin, state=state,
            ) if db_path else None
        )
        self._subscription_market_ids: dict[tuple[str, str, str], str] = {}
        self._started = False
        self._stopped = False

    def _resolve_registered_market(self, exchange_ref: str, symbol: str) -> str | None:
        connection = open_connection(self.db_path)
        try:
            exchange_id = resolve_exchange_id(connection, exchange_ref)
            if exchange_id is None:
                return None
            row = connection.execute(
                """SELECT id FROM markets
                   WHERE exchange_id = ? AND symbol = ? AND active = 1
                   LIMIT 1""",
                (exchange_id, symbol),
            ).fetchone()
            return row["id"] if row is not None else None
        finally:
            connection.close()

    def subscribe(self, exchange_id: str, symbol: str, market_id: str) -> bool:
        if self._stopped:
            raise RuntimeError("stream_engine_stopped")
        if exchange_id not in self.streams:
            raise ValueError(f"unknown_exchange:{exchange_id}")
        if self.market_resolver is None:
            raise ValueError("symbol_not_resolved:market_registry_unavailable")
        resolved_market_id = self.market_resolver(exchange_id, symbol)
        if resolved_market_id is None:
            raise ValueError("symbol_not_resolved")
        if resolved_market_id != market_id:
            raise ValueError("market_id_mismatch")
        is_new = self.subscriptions.subscribe(exchange_id, symbol, "ticker")
        key = (exchange_id, symbol, "ticker")
        registered_market_id = self._subscription_market_ids.get(key)
        if registered_market_id is not None and registered_market_id != market_id:
            self.subscriptions.unsubscribe(exchange_id, symbol, "ticker")
            raise ValueError("subscription_market_id_conflict")
        self._subscription_market_ids[key] = market_id
        if is_new:
            job_key = f"{exchange_id}:{symbol}:ticker"
            if self._started and exchange_id in self.websocket_adapters:
                self._ws_tasks[(exchange_id, symbol)] = asyncio.create_task(
                    self._run_websocket(exchange_id, symbol, market_id),
                    name=f"ws:{exchange_id}:{symbol}",
                )
            # REST polling remains an independent fallback path.
            self.scheduler.add_job(
                job_key, exchange_id,
                lambda: self._poll_ticker(exchange_id, symbol, market_id),
                interval=self.poll_interval,
            )
        return is_new

    async def unsubscribe(self, exchange_id: str, symbol: str) -> bool:
        key = (exchange_id, symbol, "ticker")
        removed = self.subscriptions.unsubscribe(exchange_id, symbol, "ticker")
        if removed:
            self._subscription_market_ids.pop(key, None)
            await self.scheduler.remove_job(f"{exchange_id}:{symbol}:ticker")
            task = self._ws_tasks.pop((exchange_id, symbol), None)
            self._ws_active.discard((exchange_id, symbol))
            if task is not None:
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)
        return removed

    async def _poll_ticker(self, exchange_id: str, symbol: str, market_id: str) -> None:
        if (exchange_id, symbol) in self._ws_active:
            return
        source_id = exchange_id
        started = self.latency.begin()
        latency_recorded = False
        try:
            raw = await self.connectors[exchange_id].fetch_ticker_raw(symbol)
            if raw is None:
                self.latency.finish(exchange_id, symbol, started)
                latency_recorded = True
                self.health.record_error(source_id, "ticker_unavailable", degraded=True)
                return
            if not isinstance(raw, dict) or not raw:
                self.latency.finish(exchange_id, symbol, started)
                latency_recorded = True
                raise ValueError("connector_ticker_must_be_nonempty_dict")
            try:
                normalized = self.normalizer.normalize(exchange_id, symbol, raw)
            except Exception:
                self.latency.finish(exchange_id, symbol, started)
                latency_recorded = True
                raise
            source_ts = normalized.row["source_ts"]
            latency = self.latency.finish(
                exchange_id, symbol, started, source_ts=source_ts,
            )
            latency_recorded = True
            if self.stale_detector.is_stale(source_ts):
                self.health.record_stale(source_id)
                logger.warning("discarded stale ticker source=%s symbol=%s", source_id, symbol)
                return
            await self.buffer.put(BufferItem(
                data_type="ticker", payload=normalized.row, source_id=source_id,
                market_id=market_id, symbol=symbol,
                source_ts=source_ts, raw_sample=raw,
            ))
            self.health.record_success(source_id, latency_ms=latency.request_ms)
        except Exception as exc:
            if not latency_recorded:
                self.latency.finish(exchange_id, symbol, started)
            self.health.record_error(source_id, f"{type(exc).__name__}: {exc}")
            raise

    async def _run_websocket(self, exchange_id: str, symbol: str, market_id: str) -> None:
        adapter = self.websocket_adapters[exchange_id]
        delay = self.reconnect_min_seconds
        while not self._ws_stop.is_set() and self.subscriptions.is_subscribed(exchange_id, symbol, "ticker"):
            try:
                async def on_ticker(raw: dict) -> None:
                    normalized = self.normalizer.normalize(exchange_id, symbol, raw)
                    source_ts = normalized.row["source_ts"]
                    if self.stale_detector.is_stale(source_ts):
                        self.health.record_stale(exchange_id)
                        return
                    await self.buffer.put(BufferItem(
                        data_type="ticker", payload=normalized.row, source_id=exchange_id,
                        market_id=market_id, symbol=symbol, source_ts=source_ts, raw_sample=raw,
                    ))
                    self._ws_active.add((exchange_id, symbol))
                    self.health.record_success(exchange_id)
                await adapter.stream(symbol, on_ticker, self._ws_stop)
                self._ws_active.discard((exchange_id, symbol))
                if not self._ws_stop.is_set():
                    raise ConnectionError("websocket_stream_ended_unexpectedly")
                delay = self.reconnect_min_seconds
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                self._ws_active.discard((exchange_id, symbol))
                self.health.record_error(exchange_id, f"websocket:{type(exc).__name__}:{exc}")
                logger.warning("websocket disconnected exchange=%s symbol=%s: %s", exchange_id, symbol, exc)
                try:
                    await asyncio.wait_for(self._ws_stop.wait(), timeout=delay)
                    return
                except asyncio.TimeoutError:
                    delay = min(self.reconnect_max_seconds, delay * 2)

    async def publish(self, event, *, market_id: str) -> None:
        if self._stopped:
            raise RuntimeError("stream_engine_stopped")
        stream = self.streams.get(event.exchange_id)
        if stream is None:
            raise ValueError(f"unknown_exchange:{event.exchange_id}")
        if event.source_ts is None or self.stale_detector.is_stale(event.source_ts):
            self.health.record_stale(event.exchange_id)
            return
        await stream.publish(event, market_id=market_id)
        self.health.record_success(event.exchange_id)

    async def start(self) -> None:
        if self._stopped:
            raise RuntimeError("stream_engine_stopped")
        if self._started:
            return
        self._started = True
        if self.worker:
            self.worker.start()
        await self.scheduler.start()
        for exchange_id, symbol, data_type in self.subscriptions.active():
            if data_type == "ticker" and exchange_id in self.websocket_adapters:
                market_id = self._subscription_market_ids.get((exchange_id, symbol, data_type))
                if market_id and (exchange_id, symbol) not in self._ws_tasks:
                    self._ws_tasks[(exchange_id, symbol)] = asyncio.create_task(
                        self._run_websocket(exchange_id, symbol, market_id),
                        name=f"ws:{exchange_id}:{symbol}",
                    )

    async def stop(self) -> None:
        if self._stopped:
            return
        self._ws_stop.set()
        ws_tasks = tuple(self._ws_tasks.values())
        for task in ws_tasks:
            task.cancel()
        if ws_tasks:
            await asyncio.gather(*ws_tasks, return_exceptions=True)
        self._ws_tasks.clear()
        self._ws_active.clear()
        await self.scheduler.stop()
        for exchange_id, _, _ in self.subscriptions.clear():
            self.health.record_disconnected(exchange_id)
        self._subscription_market_ids.clear()
        if self.worker:
            await self.worker.stop()
        self._stopped = True
