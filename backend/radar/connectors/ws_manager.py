"""WS Manager — إدارة WebSocket مع إعادة اتصال + backoff + ping/pong.

القواعد:
- WS_MAX_RETRIES = 5
- WS_BACKOFF_BASE_SEC = 1
- WS_BACKOFF_MAX_SEC = 16
- WS_PING_INTERVAL_SEC = 30
"""
from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Awaitable, Callable

WS_MAX_RETRIES = 5
WS_BACKOFF_BASE_SEC = 1
WS_BACKOFF_MAX_SEC = 16
WS_PING_INTERVAL_SEC = 30


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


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
    """يدير WebSocket lifecycle + إعادة الاتصال.

    - open_fn: async دالة تفتح الاتصال (تُعيد كائن الاتصال).
    - close_fn: async دالة تغلق الاتصال.
    - ping_fn: async دالة ping.
    - on_message: async دالة تُستدعى عند كل رسالة.
    """

    def __init__(
        self,
        *,
        exchange_id: str,
        open_fn: Callable[[], Awaitable],
        close_fn: Callable[[object], Awaitable],
        ping_fn: Callable[[object], Awaitable] | None = None,
        on_message: Callable[[dict], Awaitable] | None = None,
    ):
        self.exchange_id = exchange_id
        self.open_fn = open_fn
        self.close_fn = close_fn
        self.ping_fn = ping_fn
        self.on_message = on_message
        self.state = WSState(exchange_id=exchange_id)
        self._conn = None
        self._stop_event = asyncio.Event()
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        """بدء الحلقة (فتح + استماع + إعادة اتصال)."""
        self._stop_event.clear()
        self._task = asyncio.create_task(self._run_loop())

    async def stop(self) -> None:
        self._stop_event.set()
        if self._conn is not None:
            try:
                await self.close_fn(self._conn)
            except Exception:
                pass
            self._conn = None
        if self._task is not None:
            self._task.cancel()
            try:
                await self._task
            except Exception:
                pass
            self._task = None

    async def _run_loop(self) -> None:
        """الحلقة الرئيسية: اتصال → استماع → إعادة محاولة عند الفشل."""
        while not self._stop_event.is_set():
            try:
                await self._connect_and_listen()
            except Exception as e:
                self.state.last_error = str(e)
                if self.state.reconnect_attempts >= WS_MAX_RETRIES:
                    self.state.connected = False
                    return
                # backoff
                delay = min(
                    WS_BACKOFF_BASE_SEC * (2 ** self.state.reconnect_attempts),
                    WS_BACKOFF_MAX_SEC,
                )
                self.state.reconnect_attempts += 1
                self.state.total_reconnects += 1
                try:
                    await asyncio.wait_for(self._stop_event.wait(), timeout=delay)
                    return
                except asyncio.TimeoutError:
                    continue

    async def _connect_and_listen(self) -> None:
        self._conn = await self.open_fn()
        self.state.connected = True
        self.state.last_connected_at = _now_utc()
        self.state.reconnect_attempts = 0

        try:
            # استماع للرسائل
            while not self._stop_event.is_set():
                msg = await asyncio.wait_for(
                    self._conn.recv(), timeout=1.0
                )
                if self.on_message is not None:
                    try:
                        await self.on_message(msg)
                    except Exception:
                        pass
        except asyncio.CancelledError:
            raise
        except Exception as e:
            self.state.last_error = str(e)
            self.state.last_disconnect_at = _now_utc()
            self.state.connected = False
            try:
                await self.close_fn(self._conn)
            except Exception:
                pass
            self._conn = None
            raise
