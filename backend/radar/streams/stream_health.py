"""Evidence-based health state for individual market data sources."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import StrEnum


class HealthState(StrEnum):
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    DEGRADED = "degraded"
    STALE = "stale"
    ERROR = "error"


@dataclass
class SourceHealth:
    source_id: str
    state: HealthState = HealthState.DISCONNECTED
    observed_at: str | None = None
    last_success_at: str | None = None
    last_error: str | None = None
    latency_ms: float | None = None


class StreamHealth:
    def __init__(self):
        self.sources: dict[str, SourceHealth] = {}

    def get(self, source_id: str) -> SourceHealth:
        return self.sources.setdefault(source_id, SourceHealth(source_id))

    def record_success(self, source_id: str, *, latency_ms: float | None = None) -> SourceHealth:
        now = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        source = self.get(source_id)
        source.state = HealthState.CONNECTED
        source.observed_at = now
        source.last_success_at = now
        source.last_error = None
        source.latency_ms = latency_ms
        return source

    def record_error(
        self, source_id: str, error: str, *, degraded: bool = False,
    ) -> SourceHealth:
        source = self.get(source_id)
        source.state = HealthState.DEGRADED if degraded else HealthState.ERROR
        source.observed_at = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        source.last_error = error
        return source

    def record_disconnected(self, source_id: str) -> SourceHealth:
        source = self.get(source_id)
        source.state = HealthState.DISCONNECTED
        source.observed_at = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        return source

    def record_stale(self, source_id: str) -> SourceHealth:
        source = self.get(source_id)
        source.state = HealthState.STALE
        source.observed_at = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        return source
