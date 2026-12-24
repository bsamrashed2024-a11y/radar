"""WS Manager — WebSocket lifecycle, bounded reconnect and first-message timeout."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Awaitable, Callable

WS_MAX_RETRIES = 5
WS_BACKOFF_BASE_SEC = 1
WS_BACKOFF_MAX_SEC = 16
WS_PING_INTERVAL_SEC = 30
WS_FIRST_MESSAGE_TIMEOUT_SEC = 10


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


@dataclass
class WSState:
    exchange_id: str
    connected: bool = False
    last_connected_at: str | None = None
    last_disconnect_at: str | None = None
    last_error: str | None = None
    reconnect_attempts: int = 0
    total_reconnects: int = 0


class WSManager:
    """Manages a websocket connection.

    The first message has a bounded timeout. After that, recv is allowed to
    block normally; a quiet market is not treated as a broken connection.
    """

    def __init__(
        self, *, exchange_id: str,
        open_fn: Callable[[], Awaitable],
        close_fn: Callable[[object], Awaitable],
        ping_fn: Callable[[object], Awaitable] | None = None,
        on_message: Callable[[object], Awaitable] | None = None,
        first_message_timeout: float = WS_FIRST_MESSAGE_TIMEOUT_SEC,
        max_retries: int = WS_MAX_RETRIES,
    ):
        if first_message_timeout <= 0 or max_retries < 0:
            raise ValueError("invalid_websocket_retry_configuration")
        self.exchange_id = exchange_id
        self.open_fn = open_fn
        self.close_fn = close_fn
        self.ping_fn = ping_fn
        self.on_message = on_message
        self.first_message_timeout = first_message_timeout
        self.max_retries = max_retries
        self.state = WSState(exchange_id=exchange_id)
        self._conn = None
        self._stop_event = asyncio.Event()
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        if self._task is not None and not self._task.done():
            return
        self._stop_event.clear()
        self._task = asyncio.create_task(self._run_loop())

    async def stop(self) -> None:
        self._stop_event.set()
        task = self._task
        if task is not None:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
            self._task = None
        if self._conn is not None:
            conn, self._conn = self._conn, None
            try:
                await self.close_fn(conn)
            except Exception:
                pass
        self.state.connected = False

    async def _run_loop(self) -> None:
        retries = 0
        while not self._stop_event.is_set():
            try:
                await self._connect_and_listen()
                if self._stop_event.is_set():
                    return
                raise ConnectionError("websocket_listener_ended")
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                self.state.connected = False
                self.state.last_error = f"{type(exc).__name__}: {exc}"
                self.state.last_disconnect_at = _now_utc()
                await self._close_current()
                if self._stop_event.is_set() or retries >= self.max_retries:
                    return
                delay = min(WS_BACKOFF_BASE_SEC * (2 ** retries), WS_BACKOFF_MAX_SEC)
                retries += 1
                self.state.reconnect_attempts = retries
                self.state.total_reconnects += 1
                try:
                    await asyncio.wait_for(self._stop_event.wait(), timeout=delay)
                    return
                except asyncio.TimeoutError:
                    continue

    async def _connect_and_listen(self) -> None:
        self._conn = await self.open_fn()
        # Do not mark the source connected until a real first frame arrives.
        first = await asyncio.wait_for(
            self._conn.recv(), timeout=self.first_message_timeout
        )
        self.state.connected = True
        self.state.last_connected_at = _now_utc()
        self.state.last_error = None
        self.state.reconnect_attempts = 0
        if self.on_message is not None:
            await self.on_message(first)

        while not self._stop_event.is_set():
            msg = await self._conn.recv()
            if self.on_message is not None:
                await self.on_message(msg)

    async def _close_current(self) -> None:
        if self._conn is None:
            return
        conn, self._conn = self._conn, None
        try:
            await self.close_fn(conn)
        except Exception:
            pass
