"""Per-exchange REST and WebSocket token buckets."""
from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class RateLimit:
    rest_per_second: float
    websocket_per_second: float


DEFAULT_LIMITS = {
    "binance": RateLimit(5.0, 5.0),
    "bybit": RateLimit(5.0, 5.0),
    "okx": RateLimit(5.0, 5.0),
    "coinbase": RateLimit(5.0, 5.0),
    "kraken": RateLimit(1.0, 1.0),
    "kucoin": RateLimit(4.0, 4.0),
    "gateio": RateLimit(5.0, 5.0),
    "bitget": RateLimit(5.0, 5.0),
    "mexc": RateLimit(5.0, 5.0),
    "htx": RateLimit(5.0, 5.0),
}


class _TokenBucket:
    def __init__(self, rate: float, *, clock: Callable[[], float] = time.monotonic):
        if rate <= 0:
            raise ValueError("rate must be positive")
        self.rate = rate
        self.capacity = max(1.0, rate)
        self.tokens = self.capacity
        self.clock = clock
        self.updated_at = clock()
        self.lock = asyncio.Lock()

    async def acquire(self) -> float:
        waited = 0.0
        async with self.lock:
            while True:
                now = self.clock()
                self.tokens = min(
                    self.capacity, self.tokens + max(0.0, now - self.updated_at) * self.rate,
                )
                self.updated_at = now
                if self.tokens >= 1.0:
                    self.tokens -= 1.0
                    return waited
                delay = (1.0 - self.tokens) / self.rate
                await asyncio.sleep(delay)
                waited += delay


class RateLimiter:
    """Conservative per-platform REST and WebSocket pacing.

    Values are local pacing ceilings, not claims about exchange-published
    quotas. Callers may supply lower rates after configuring an account.
    """

    def __init__(self, limits: dict[str, RateLimit] | None = None):
        self.limits = {**DEFAULT_LIMITS, **(limits or {})}
        self._buckets: dict[tuple[str, str], _TokenBucket] = {}

    def _bucket(self, exchange_id: str, transport: str) -> _TokenBucket:
        if transport not in {"rest", "websocket"}:
            raise ValueError(f"unsupported_transport:{transport}")
        try:
            limit = self.limits[exchange_id]
        except KeyError as exc:
            raise ValueError(f"unknown_exchange:{exchange_id}") from exc
        key = (exchange_id, transport)
        if key not in self._buckets:
            rate = (limit.rest_per_second if transport == "rest"
                    else limit.websocket_per_second)
            self._buckets[key] = _TokenBucket(rate)
        return self._buckets[key]

    async def acquire(self, exchange_id: str, transport: str = "rest") -> float:
        return await self._bucket(exchange_id, transport).acquire()
