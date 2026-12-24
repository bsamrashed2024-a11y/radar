"""Canonical external-market instrument registry."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Instrument:
    id: str
    market_type: str
    symbol: str
    name: str
    instrument_type: str
    price_type: str
    source_id: str
    source_symbol: str
    quote_currency: str | None = None
    unit: str | None = None
    expected_delay_seconds: int | None = None
    reliability: float | None = None
    coverage_status: str = "AVAILABLE"
    trading_hours: str | None = None
    source_reference: str | None = None


# Yahoo symbols ending in =F are futures contracts, never spot prices.
DEFAULT_INSTRUMENTS: tuple[Instrument, ...] = (
    Instrument("gold_spot", "metals", "XAUUSD", "Gold spot", "spot", "price", "yahoo_finance", "XAUUSD=X", "USD", "USD/oz", reliability=0.55, source_reference="Yahoo Finance chart endpoint; indicative, not an exchange feed"),
    Instrument("gold_future", "metals", "GC", "Gold futures continuous", "future", "price", "yahoo_finance", "GC=F", "USD", "USD/oz", reliability=0.55),
    Instrument("silver_spot", "metals", "XAGUSD", "Silver spot", "spot", "price", "yahoo_finance", "XAGUSD=X", "USD", "USD/oz", reliability=0.55),
    Instrument("silver_future", "metals", "SI", "Silver futures continuous", "future", "price", "yahoo_finance", "SI=F", "USD", "USD/oz", reliability=0.55),
    Instrument("platinum_future", "metals", "PL", "Platinum futures continuous", "future", "price", "yahoo_finance", "PL=F", "USD", "USD/oz", reliability=0.55),
    Instrument("palladium_future", "metals", "PA", "Palladium futures continuous", "future", "price", "yahoo_finance", "PA=F", "USD", "USD/oz", reliability=0.55),
    Instrument("wti_future", "energy", "WTI", "WTI crude oil futures continuous", "future", "price", "yahoo_finance", "CL=F", "USD", "USD/barrel", reliability=0.55),
    Instrument("brent_future", "energy", "BRENT", "Brent crude oil futures continuous", "future", "price", "yahoo_finance", "BZ=F", "USD", "USD/barrel", reliability=0.55),
    Instrument("natural_gas_future", "energy", "NG", "Natural gas futures continuous", "future", "price", "yahoo_finance", "NG=F", "USD", "USD/MMBtu", reliability=0.55),
    Instrument("copper_future", "energy", "HG", "Copper futures continuous", "future", "price", "yahoo_finance", "HG=F", "USD", "USD/lb", reliability=0.55),
    Instrument("dxy_index", "forex", "DXY", "US Dollar Index", "index", "index_level", "yahoo_finance", "DX-Y.NYB", "USD", "index points", reliability=0.55),
    Instrument("eurusd", "forex", "EURUSD", "Euro / US Dollar", "fx_pair", "price", "yahoo_finance", "EURUSD=X", "USD", "USD per EUR", reliability=0.55),
    Instrument("gbpusd", "forex", "GBPUSD", "Pound / US Dollar", "fx_pair", "price", "yahoo_finance", "GBPUSD=X", "USD", "USD per GBP", reliability=0.55),
    Instrument("usdjpy", "forex", "USDJPY", "US Dollar / Japanese Yen", "fx_pair", "price", "yahoo_finance", "JPY=X", "JPY", "JPY per USD", reliability=0.55),
    Instrument("sp500", "equities", "SPX", "S&P 500 index", "index", "index_level", "yahoo_finance", "^GSPC", "USD", "index points", reliability=0.55),
    Instrument("nasdaq100", "equities", "NDX", "Nasdaq 100 index", "index", "index_level", "yahoo_finance", "^NDX", "USD", "index points", reliability=0.55),
    Instrument("dow30", "equities", "DJI", "Dow Jones Industrial Average", "index", "index_level", "yahoo_finance", "^DJI", "USD", "index points", reliability=0.55),
    Instrument("russell2000", "equities", "RUT", "Russell 2000 index", "index", "index_level", "yahoo_finance", "^RUT", "USD", "index points", reliability=0.55),
    Instrument("vix", "equities", "VIX", "CBOE Volatility Index", "index", "index_level", "yahoo_finance", "^VIX", "USD", "index points", reliability=0.55),
    Instrument("us10y", "macro", "US10Y", "US Treasury 10Y yield", "yield", "yield_percent", "yahoo_finance", "^TNX", "%", "percent", reliability=0.55, source_reference="Yahoo ^TNX convention; normalize to percentage points and validate against FRED DGS10"),
    Instrument("fed_funds", "macro", "FEDFUNDS", "Federal funds effective rate", "macro", "macro_value", "fred", "FEDFUNDS", "%", "percent", coverage_status="ADAPTER_REQUIRED", reliability=0.95),
    Instrument("cpi", "macro", "CPIAUCSL", "Consumer Price Index", "macro", "macro_value", "fred", "CPIAUCSL", "index", "index points", coverage_status="ADAPTER_REQUIRED", reliability=0.95),
    Instrument("eia_crude_inventory", "macro", "WCESTUS1", "US commercial crude oil inventories", "inventory", "macro_value", "eia", "PET.WCESTUS1.W", "thousand barrels", "thousand barrels", coverage_status="ADAPTER_REQUIRED", reliability=0.95),
)


class InstrumentRegistry:
    """In-memory immutable catalogue; database rows are synchronized by the repo."""

    def __init__(self, instruments: Iterable[Instrument] = DEFAULT_INSTRUMENTS):
        items = tuple(instruments)
        ids = [item.id for item in items]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate_instrument_id")
        symbols = [(i.market_type, i.symbol, i.instrument_type) for i in items]
        if len(symbols) != len(set(symbols)):
            raise ValueError("duplicate_instrument_identity")
        for item in items:
            if item.reliability is not None and not 0 <= item.reliability <= 1:
                raise ValueError(f"invalid_reliability:{item.id}")
            if item.expected_delay_seconds is not None and item.expected_delay_seconds < 0:
                raise ValueError(f"invalid_expected_delay:{item.id}")
        self._items = {item.id: item for item in items}

    def all(self) -> tuple[Instrument, ...]:
        return tuple(self._items.values())

    def get(self, instrument_id: str) -> Instrument:
        try:
            return self._items[instrument_id]
        except KeyError as exc:
            raise KeyError(f"unknown_instrument:{instrument_id}") from exc

    def by_market(self, market_type: str) -> tuple[Instrument, ...]:
        return tuple(i for i in self._items.values() if i.market_type == market_type)

    def by_source(self, source_id: str) -> tuple[Instrument, ...]:
        return tuple(i for i in self._items.values() if i.source_id == source_id)
