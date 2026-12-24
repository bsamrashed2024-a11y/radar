"""Bounded retry and network diagnostics for public exchange REST requests.

No VPN, proxy rotation, undocumented endpoints, or geographic restriction bypass.
"""
from __future__ import annotations

import asyncio
import random
import socket
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any, Awaitable, Callable

import httpx


RETRYABLE_STATUS = frozenset({429, 500, 502, 503, 504})
NEVER_RETRY_STATUS = frozenset({403, 451})


class SmartConnection:
    def __init__(
        self, *, max_retries: int = 2, base_delay: float = 0.5,
        max_delay: float = 8.0, retry_after_cap: float = 30.0,
        sleep: Callable[[float], Awaitable[Any]] = asyncio.sleep,
        random_fn: Callable[[], float] = random.random,
    ):
        if max_retries < 0 or base_delay < 0 or max_delay < 0 or retry_after_cap < 0:
            raise ValueError("retry limits must be non-negative")
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.retry_after_cap = retry_after_cap
        self._sleep = sleep
        self._random = random_fn

    @staticmethod
    def _retry_after(response: httpx.Response) -> float | None:
        raw = response.headers.get("Retry-After")
        if not raw:
            return None
        try:
            return max(0.0, float(raw))
        except (TypeError, ValueError):
            try:
                dt = parsedate_to_datetime(raw)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return max(0.0, (dt - datetime.now(timezone.utc)).total_seconds())
            except (TypeError, ValueError, OverflowError):
                return None

    async def request(self, request_fn, *args, **kwargs):
        """Call an async HTTP request with bounded retries for transient failures."""
        attempt = 0
        while True:
            try:
                response = await request_fn(*args, **kwargs)
            except (httpx.TimeoutException, httpx.NetworkError, OSError, asyncio.TimeoutError):
                if attempt >= self.max_retries:
                    raise
                delay = min(self.max_delay, self.base_delay * (2 ** attempt))
                delay *= 0.5 + self._random()
                await self._sleep(delay)
                attempt += 1
                continue

            status = getattr(response, "status_code", None)
            if status in NEVER_RETRY_STATUS or status not in RETRYABLE_STATUS:
                return response
            if attempt >= self.max_retries:
                return response

            retry_after = self._retry_after(response) if status == 429 else None
            if retry_after is not None:
                # Never retry earlier than the server asks; if excessive, return
                # the response rather than sleeping indefinitely.
                if retry_after > self.retry_after_cap:
                    return response
                delay = retry_after
            else:
                delay = min(self.max_delay, self.base_delay * (2 ** attempt))
                delay *= 0.5 + self._random()
            await self._sleep(delay)
            attempt += 1

    async def diagnose_dns(self, host: str, *, port: int = 443) -> dict[str, Any]:
        try:
            loop = asyncio.get_running_loop()
            records = await loop.getaddrinfo(host, port, type=socket.SOCK_STREAM)
            return {"host": host, "port": port, "status": "ok",
                    "addresses": sorted({item[4][0] for item in records})}
        except socket.gaierror as exc:
            return {"host": host, "port": port, "status": "dns_error",
                    "error": str(exc)}
        except (OSError, asyncio.TimeoutError) as exc:
            return {"host": host, "port": port, "status": "network_error",
                    "error": str(exc)}
