"""Reference-counted market subscription registry."""
from __future__ import annotations

from collections import Counter


class SubscriptionManager:
    def __init__(self):
        self._counts: Counter[tuple[str, str, str]] = Counter()

    def subscribe(self, exchange_id: str, symbol: str, data_type: str = "ticker") -> bool:
        if not exchange_id or not symbol:
            raise ValueError("exchange_id and symbol are required")
        key = (exchange_id, symbol, data_type)
        first = self._counts[key] == 0
        self._counts[key] += 1
        return first

    def unsubscribe(self, exchange_id: str, symbol: str, data_type: str = "ticker") -> bool:
        key = (exchange_id, symbol, data_type)
        if self._counts.get(key, 0) <= 0:
            return False
        self._counts[key] -= 1
        if self._counts[key] == 0:
            del self._counts[key]
            return True
        return False

    def is_subscribed(self, exchange_id: str, symbol: str, data_type: str = "ticker") -> bool:
        return self._counts.get((exchange_id, symbol, data_type), 0) > 0

    def active(self) -> tuple[tuple[str, str, str], ...]:
        return tuple(self._counts)

    def clear(self) -> tuple[tuple[str, str, str], ...]:
        removed = self.active()
        self._counts.clear()
        return removed
