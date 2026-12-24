"""Source timestamp parsing and stale market-data detection."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


class StaleDataDetector:
    def __init__(self, max_age_seconds: float = 30.0):
        if max_age_seconds < 0:
            raise ValueError("max_age_seconds must be non-negative")
        self.max_age_seconds = max_age_seconds

    @staticmethod
    def parse_timestamp(value: Any) -> datetime | None:
        if isinstance(value, datetime):
            dt = value
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            magnitude = abs(value)
            seconds = value / 1000 if magnitude >= 100_000_000_000 else value
            try:
                dt = datetime.fromtimestamp(seconds, tz=timezone.utc)
            except (OverflowError, OSError, ValueError):
                return None
        elif isinstance(value, str) and value:
            try:
                dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
            except ValueError:
                try:
                    return StaleDataDetector.parse_timestamp(float(value))
                except ValueError:
                    return None
        else:
            return None
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)

    def is_stale(self, source_ts: Any, *, now: datetime | None = None) -> bool:
        timestamp = self.parse_timestamp(source_ts)
        if timestamp is None:
            return True
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            current = current.replace(tzinfo=timezone.utc)
        age = (current.astimezone(timezone.utc) - timestamp).total_seconds()
        return age > self.max_age_seconds
