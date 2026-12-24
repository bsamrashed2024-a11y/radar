"""Measured request and source-data latency."""
from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable


@dataclass(frozen=True)
class LatencySample:
    exchange_id: str
    symbol: str
    request_ms: float
    source_delay_ms: float | None
    observed_at: str


class LatencyTracker:
    def __init__(self, *, clock: Callable[[], float] = time.perf_counter):
        self.clock = clock
        self.samples: list[LatencySample] = []

    def begin(self) -> float:
        return self.clock()

    def finish(
        self, exchange_id: str, symbol: str, started_at: float,
        *, source_ts: str | None = None,
    ) -> LatencySample:
        request_ms = max(0.0, (self.clock() - started_at) * 1000)
        now = datetime.now(timezone.utc)
        source_delay = None
        if source_ts:
            try:
                source_time = datetime.fromisoformat(source_ts.replace("Z", "+00:00"))
                if source_time.tzinfo is None:
                    source_time = source_time.replace(tzinfo=timezone.utc)
                source_delay = (now - source_time.astimezone(timezone.utc)).total_seconds() * 1000
            except (TypeError, ValueError):
                source_delay = None
        sample = LatencySample(
            exchange_id, symbol, request_ms, source_delay,
            now.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        )
        self.samples.append(sample)
        return sample
