"""Bounded, fail-closed Binance Spot depth collector.

It buffers WebSocket diffs while obtaining a REST snapshot, publishes the
snapshot only after a diff bridges its update boundary, then persists
contiguous updates. No automatic resync/retry policy is assumed.
"""
from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import datetime, timezone
from uuid import uuid4

import httpx

from radar.b01.binance_spot_depth import (
    BinanceDepthEvent,
    BinanceDepthProtocolError,
    BinanceHttpStateError,
    BinanceSpotDepthAdapter,
    accept_snapshot,
    apply_event,
    build_session,
    validate_snapshot_limit,
)
from radar.b01.liquidity import BookIntegrity, BookValidationError
from radar.b01.writer import B01ObservationWriter


SOURCE_ID = "binance"
PROFILE_VERSION = "binance-spot-depth-v1"
CONTRACT_VERSION = "b01-v1"


def _source_iso(timestamp_ms: int | None) -> str | None:
    if timestamp_ms is None:
        return None
    return datetime.fromtimestamp(timestamp_ms / 1000, tz=timezone.utc).isoformat(
        timespec="milliseconds"
    ).replace("+00:00", "Z")


class BinanceSpotBookCollector:
    def __init__(
        self,
        *,
        writer: B01ObservationWriter,
        clock: Callable[[], str],
        adapter: BinanceSpotDepthAdapter | None = None,
        epoch_factory: Callable[[], str] = lambda: str(uuid4()),
    ):
        self.writer = writer
        self.clock = clock
        self.adapter = adapter or BinanceSpotDepthAdapter()
        self.connection_epoch = epoch_factory()
        if not self.connection_epoch:
            raise ValueError("connection_epoch_required")

    def _state(self, *, market_id: str, health: str, integrity: str,
               sequence_id: str | None, source_ts: str | None, reason: str | None) -> None:
        self.writer.write_stream_state(
            market_id=market_id, source_id=SOURCE_ID, metric_id="orderbook",
            connection_epoch=self.connection_epoch, connection_health=health,
            integrity_status=integrity, last_sequence_id=sequence_id,
            last_source_ts=source_ts, reason_code=reason, updated_at=self.clock(),
        )

    @staticmethod
    def _error_state(error: Exception) -> tuple[str, str, str]:
        if isinstance(error, BinanceHttpStateError):
            health = error.state if error.state != "ERROR" else "DEGRADED"
            reason = f"http_{error.status_code}"
            if error.retry_after:
                reason += f"_retry_after_{error.retry_after}"
            return health, "STALE", reason
        if isinstance(error, (BookValidationError, BinanceDepthProtocolError)):
            return "DEGRADED", "GAP_DETECTED", str(error)[:120]
        return "DEGRADED", "STALE", "websocket_or_persistence_error"

    @staticmethod
    async def _next_event(queue: asyncio.Queue, stop: asyncio.Event,
                          reader_done: asyncio.Event) -> BinanceDepthEvent | None:
        if not queue.empty():
            return queue.get_nowait()
        if stop.is_set() or reader_done.is_set():
            return None
        get_task = asyncio.create_task(queue.get())
        stop_task = asyncio.create_task(stop.wait())
        done_task = asyncio.create_task(reader_done.wait())
        done, pending = await asyncio.wait(
            {get_task, stop_task, done_task}, return_when=asyncio.FIRST_COMPLETED
        )
        for task in pending:
            task.cancel()
        if pending:
            await asyncio.gather(*pending, return_exceptions=True)
        if get_task in done:
            return get_task.result()
        if not queue.empty():
            return queue.get_nowait()
        return None

    def _write_book(self, *, market_id: str, session, sequence_id: str,
                    source_ts: str | None, kind: str) -> None:
        now = self.clock()
        self.writer.write_orderbook(
            market_id=market_id, source_id=SOURCE_ID,
            connection_epoch=self.connection_epoch, sequence_id=sequence_id,
            session=session, source_ts=source_ts, received_at=now, as_of=now,
            profile_version=PROFILE_VERSION, contract_version=CONTRACT_VERSION,
            observation_kind=kind, connection_health="CONNECTED",
            data_state="PARTIAL",
        )

    async def collect(
        self,
        *,
        stop: asyncio.Event,
        market_id: str,
        symbol: str,
        snapshot_limit: int,
        buffer_capacity: int,
        client: httpx.AsyncClient | None = None,
        connect=None,
        update_speed: str = "100ms",
    ) -> dict:
        if isinstance(buffer_capacity, bool) or not isinstance(buffer_capacity, int) or buffer_capacity <= 0:
            raise ValueError("positive_buffer_capacity_required")
        validate_snapshot_limit(snapshot_limit)
        session = build_session(
            market_id=market_id, source_id=SOURCE_ID,
            connection_epoch=self.connection_epoch,
        )
        queue: asyncio.Queue = asyncio.Queue(maxsize=buffer_capacity)
        reader_done = asyncio.Event()
        overflow = asyncio.Event()
        reader_errors: list[Exception] = []

        async def read_diffs():
            try:
                kwargs = {"update_speed": update_speed}
                if connect is not None:
                    kwargs["connect"] = connect
                async for event in self.adapter.events(symbol, stop, **kwargs):
                    try:
                        queue.put_nowait(event)
                    except asyncio.QueueFull:
                        overflow.set()
                        stop.set()
                        break
            except Exception as exc:
                reader_errors.append(exc)
            finally:
                reader_done.set()

        reader_task = asyncio.create_task(read_diffs())
        written = 0
        bridged = False
        reason = None
        health = "DISCONNECTED"
        integrity = "STALE"
        last_sequence = None
        last_source_ts = None
        try:
            try:
                snapshot = await self.adapter.fetch_snapshot(
                    symbol, limit=snapshot_limit, client=client
                )
                accept_snapshot(session, snapshot)
                snapshot_session = build_session(
                    market_id=market_id, source_id=SOURCE_ID,
                    connection_epoch=self.connection_epoch,
                )
                accept_snapshot(snapshot_session, snapshot)
            except Exception as exc:
                health, integrity, reason = self._error_state(exc)
                return {
                    "status": "UNAVAILABLE", "reason": reason, "written": 0,
                    "connection_epoch": self.connection_epoch,
                }

            snapshot_sequence = session.last_sequence
            while True:
                if overflow.is_set():
                    session.integrity, session.reason, session.book = BookIntegrity.GAP_DETECTED, "diff_buffer_overflow", None
                    health, integrity, reason = "DEGRADED", "GAP_DETECTED", "diff_buffer_overflow"
                    break
                event = await self._next_event(queue, stop, reader_done)
                if overflow.is_set():
                    session.integrity, session.reason, session.book = BookIntegrity.GAP_DETECTED, "diff_buffer_overflow", None
                    health, integrity, reason = "DEGRADED", "GAP_DETECTED", "diff_buffer_overflow"
                    break
                if event is None:
                    if reader_errors:
                        health, integrity, reason = self._error_state(reader_errors[0])
                    elif stop.is_set():
                        health, integrity, reason = "DISCONNECTED", "STALE", "stop_requested"
                    else:
                        health, integrity, reason = "DISCONNECTED", "STALE", "stream_ended"
                    session.integrity, session.reason, session.book = BookIntegrity.STALE, reason, None
                    break
                if not isinstance(event, BinanceDepthEvent):
                    health, integrity, reason = "DEGRADED", "GAP_DETECTED", "invalid_depth_event_type"
                    stop.set()
                    break
                if not bridged:
                    if event.final_update_id <= int(snapshot_sequence):
                        continue
                    if event.first_update_id > int(snapshot_sequence) + 1:
                        session.integrity = BookIntegrity.GAP_DETECTED
                        session.reason = "snapshot_diff_boundary_gap"
                        health, integrity, reason = "CONNECTED", "GAP_DETECTED", "snapshot_diff_boundary_gap"
                        stop.set()
                        break
                try:
                    outcome = apply_event(session, event)
                except (BookValidationError, BinanceDepthProtocolError) as exc:
                    health, integrity, reason = "CONNECTED", "GAP_DETECTED", str(exc)[:120]
                    stop.set()
                    break
                if outcome == "STALE_IGNORED":
                    continue
                source_ts = _source_iso(event.event_time_ms)
                if not bridged:
                    # Persist the original snapshot only after the first bridging diff
                    # has produced a valid candidate book.
                    self._write_book(
                        market_id=market_id, session=snapshot_session,
                        sequence_id=snapshot_sequence, source_ts=None, kind="SNAPSHOT",
                    )
                    written += 1
                    bridged = True
                self._write_book(
                    market_id=market_id, session=session,
                    sequence_id=event.sequence_id, source_ts=source_ts, kind="DIFF",
                )
                written += 1
                health, integrity = "CONNECTED", "SYNCED"
                last_sequence, last_source_ts = event.sequence_id, source_ts
        except Exception as exc:
            health, integrity, reason = self._error_state(exc)
            session.integrity, session.reason, session.book = BookIntegrity.STALE, reason, None
            stop.set()
        finally:
            stop.set()
            await reader_task
            if integrity == "GAP_DETECTED":
                health = "DISCONNECTED"
            if reason is None:
                health, integrity, reason = "DISCONNECTED", "STALE", "stop_requested"
            self._state(
                market_id=market_id, health=health, integrity=integrity,
                sequence_id=last_sequence, source_ts=last_source_ts, reason=reason,
            )

        return {
            "status": "GAP_DETECTED" if integrity == "GAP_DETECTED"
                      else ("PARTIAL" if bridged and written > 0 else "UNAVAILABLE"),
            "reason": reason,
            "written": written,
            "connection_epoch": self.connection_epoch,
            "last_sequence_id": last_sequence,
            "continuity": "CONTIGUOUS_UNTIL_STOP" if bridged and integrity != "GAP_DETECTED" else "NOT_ESTABLISHED",
            "data_state": "PARTIAL",
            "checksum_status": session.checksum_status,
        }
