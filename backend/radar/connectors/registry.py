"""Registry — سجل المنصات العشر + حالاتها.

كل منصة لها:
- connector class
- capabilities (CapabilityMatrix)
- آخر حالة اتصال (من source_status)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

EXCHANGES: tuple[str, ...] = (
    "binance", "bybit", "okx", "coinbase", "kraken",
    "kucoin", "gateio", "bitget", "mexc", "htx",
)


@dataclass
class ExchangeRegistration:
    exchange_id: str
    connector_factory: Callable | None = None
    display_name: str = ""
    notes: str = ""


class Registry:
    """سجل المنصات العشر.

    - يُسجّل كل منصة بموصلها.
    - يوفّر وصولًا سريعًا لأي موصل.
    """

    def __init__(self):
        self._registry: dict[str, ExchangeRegistration] = {}
        for ex in EXCHANGES:
            self._registry[ex] = ExchangeRegistration(
                exchange_id=ex,
                display_name=ex.title(),
            )

    def register(self, exchange_id: str, factory: Callable, display_name: str = "") -> None:
        if exchange_id not in self._registry:
            raise ValueError(f"unknown_exchange:{exchange_id}")
        self._registry[exchange_id].connector_factory = factory
        if display_name:
            self._registry[exchange_id].display_name = display_name

    def get_factory(self, exchange_id: str) -> Callable:
        reg = self._registry.get(exchange_id)
        if reg is None or reg.connector_factory is None:
            raise ValueError(f"connector_not_registered:{exchange_id}")
        return reg.connector_factory

    def create(self, exchange_id: str) -> object:
        """ينشئ موصلًا جديدًا للمنصة."""
        return self.get_factory(exchange_id)()

    def list_all(self) -> list[str]:
        return list(self._registry.keys())

    def list_registered(self) -> list[str]:
        return [ex for ex, reg in self._registry.items()
                if reg.connector_factory is not None]


# السجل العام
default_registry = Registry()
