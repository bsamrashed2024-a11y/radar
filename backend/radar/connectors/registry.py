"""Registry — سجل المنصات العشر مع تسجيل موصلاتها افتراضيًا."""
from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module
from typing import Callable

EXCHANGES: tuple[str, ...] = (
    "binance", "bybit", "okx", "coinbase", "kraken",
    "kucoin", "gateio", "bitget", "mexc", "htx",
)

# تحميل كسول لتجنب فرض اعتماد الاستيراد على كل موصل عند بدء التطبيق.
_CONNECTOR_TYPES = {
    "binance": ("binance_connector", "BinanceConnector"),
    "bybit": ("bybit_connector", "BybitConnector"),
    "okx": ("okx_connector", "OKXConnector"),
    "coinbase": ("coinbase_connector", "CoinbaseConnector"),
    "kraken": ("kraken_connector", "KrakenConnector"),
    "kucoin": ("kucoin_connector", "KuCoinConnector"),
    "gateio": ("gateio_connector", "GateioConnector"),
    "bitget": ("bitget_connector", "BitgetConnector"),
    "mexc": ("mexc_connector", "MEXCConnector"),
    "htx": ("htx_connector", "HTXConnector"),
}


@dataclass
class ExchangeRegistration:
    exchange_id: str
    connector_factory: Callable | None = None
    display_name: str = ""
    notes: str = ""


class Registry:
    """يسجل المنصات العشر تلقائيًا ويتيح استبدال factory عند الحاجة."""

    def __init__(self, *, auto_register: bool = True):
        self._registry: dict[str, ExchangeRegistration] = {
            ex: ExchangeRegistration(exchange_id=ex, display_name=ex.title())
            for ex in EXCHANGES
        }
        if auto_register:
            for exchange_id in EXCHANGES:
                module_name, class_name = _CONNECTOR_TYPES[exchange_id]
                self.register(
                    exchange_id,
                    self._lazy_factory(module_name, class_name),
                )

    @staticmethod
    def _lazy_factory(module_name: str, class_name: str) -> Callable:
        def factory():
            module = import_module(f"radar.connectors.{module_name}")
            connector_type = getattr(module, class_name)
            return connector_type()
        return factory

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
        return self.get_factory(exchange_id)()

    def list_all(self) -> list[str]:
        return list(self._registry)

    def list_registered(self) -> list[str]:
        return [ex for ex, reg in self._registry.items()
                if reg.connector_factory is not None]


default_registry = Registry()
