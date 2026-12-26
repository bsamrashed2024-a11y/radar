"""Canonical external-market instrument registry."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


MARKET_TYPES: tuple[str, ...] = (
    "crypto", "metals", "energy", "forex", "equities", "macro",
)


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
    coverage_status: str = "PARTIAL"
    trading_hours: str | None = None
    source_reference: str | None = None


# Yahoo symbols ending in =F are futures contracts, never spot prices.
DEFAULT_INSTRUMENTS: tuple[Instrument, ...] = (
    Instrument("gold_spot", "metals", "XAUUSD", "Gold spot", "spot", "price", "metalcharts", "XAU-USD-SPOT", "USD", "USD/oz", expected_delay_seconds=None, coverage_status="PARTIAL", reliability=None, source_reference="MetalCharts free-tier spot quote; public display requires visible attribution link to https://metalcharts.org. A free API key is required for all metals except keyless XAU."),
    Instrument("gold_future", "metals", "GC", "Gold futures continuous", "future", "price", "yahoo_finance", "GC=F", "USD", "USD/oz", reliability=None),
    Instrument("silver_spot", "metals", "XAGUSD", "Silver spot", "spot", "price", "metalcharts", "XAG-USD-SPOT", "USD", "USD/oz", expected_delay_seconds=None, coverage_status="PARTIAL", reliability=None, source_reference="MetalCharts free-tier spot quote; public display requires visible attribution link to https://metalcharts.org. A free API key is required for all metals except keyless XAU."),
    Instrument("silver_future", "metals", "SI", "Silver futures continuous", "future", "price", "yahoo_finance", "SI=F", "USD", "USD/oz", reliability=None),
    Instrument("platinum_future", "metals", "PL", "Platinum futures continuous", "future", "price", "yahoo_finance", "PL=F", "USD", "USD/oz", reliability=None),
    Instrument("palladium_future", "metals", "PA", "Palladium futures continuous", "future", "price", "yahoo_finance", "PA=F", "USD", "USD/oz", reliability=None),
    Instrument("platinum_spot", "metals", "XPTUSD", "Platinum spot", "spot", "price", "metalcharts", "XPT-USD-SPOT", "USD", "USD/oz", expected_delay_seconds=None, coverage_status="PARTIAL", reliability=None, source_reference="MetalCharts free-tier spot quote; public display requires visible attribution link to https://metalcharts.org. A free API key is required for all metals except keyless XAU."),
    Instrument("palladium_spot", "metals", "XPDUSD", "Palladium spot", "spot", "price", "metalcharts", "XPD-USD-SPOT", "USD", "USD/oz", expected_delay_seconds=None, coverage_status="PARTIAL", reliability=None, source_reference="MetalCharts free-tier spot quote; public display requires visible attribution link to https://metalcharts.org. A free API key is required for all metals except keyless XAU."),
    Instrument("copper_spot", "metals", "HGUSD", "Copper spot", "spot", "price", "metalcharts", "HG-USD-SPOT", "USD", "USD/lb", expected_delay_seconds=None, coverage_status="PARTIAL", reliability=None, source_reference="MetalCharts free-tier spot quote; public display requires visible attribution link to https://metalcharts.org. A free API key is required for all metals except keyless XAU."),
    Instrument("wti_future", "energy", "WTI", "WTI crude oil futures continuous", "future", "price", "yahoo_finance", "CL=F", "USD", "USD/barrel", reliability=None),
    Instrument("brent_future", "energy", "BRENT", "Brent crude oil futures continuous", "future", "price", "yahoo_finance", "BZ=F", "USD", "USD/barrel", reliability=None),
    Instrument("natural_gas_future", "energy", "NG", "Natural gas futures continuous", "future", "price", "yahoo_finance", "NG=F", "USD", "USD/MMBtu", reliability=None),
    Instrument("eia_gasoline_inventory", "energy", "US_GASOLINE_STOCKS", "US weekly total gasoline stocks", "inventory", "macro_value", "eia", "PET.WGTSTUS1.W", None, "thousand barrels", expected_delay_seconds=604800, coverage_status="PARTIAL", reliability=None, source_reference="EIA weekly U.S. ending stocks of total gasoline; official source: https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=W&n=PET&s=WGTSTUS1."),
    Instrument("eia_distillate_inventory", "energy", "US_DISTILLATE_STOCKS", "US weekly distillate fuel oil stocks", "inventory", "macro_value", "eia", "PET.WDISTUS1.W", None, "thousand barrels", expected_delay_seconds=604800, coverage_status="PARTIAL", reliability=None, source_reference="EIA weekly U.S. ending stocks of distillate fuel oil; official source: https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=W&n=PET&s=WDISTUS1."),
    Instrument("eia_crude_production", "energy", "US_CRUDE_PRODUCTION", "US weekly field production of crude oil", "production", "macro_value", "eia", "PET.WCRFPUS2.W", None, "thousand barrels per day", expected_delay_seconds=604800, coverage_status="PARTIAL", reliability=None, source_reference="EIA weekly U.S. field production of crude oil; official source: https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=W&n=PET&s=WCRFPUS2."),
    Instrument("eia_natural_gas_storage", "energy", "US_NATGAS_STORAGE", "Lower 48 weekly working natural gas storage", "inventory", "macro_value", "eia", "NG.NW2_EPG0_SWO_R48_BCF.W", None, "billion cubic feet", expected_delay_seconds=604800, coverage_status="PARTIAL", reliability=None, source_reference="EIA weekly Lower 48 States natural gas working underground storage; official API dashboard: https://www.eia.gov/opendata/browser/natural-gas/stor/wkly."),
    Instrument("eia_wti_spot", "energy", "WTI_SPOT", "WTI Cushing daily spot price", "spot", "price", "eia", "PET.RWTC.D", "USD", "USD/barrel", expected_delay_seconds=86400, coverage_status="PARTIAL", reliability=None, source_reference="EIA daily Cushing, Oklahoma WTI spot price; official source: https://www.eia.gov/opendata/petroleum_dashboard.php."),
    Instrument("eia_brent_spot", "energy", "BRENT_SPOT", "Europe Brent daily spot price", "spot", "price", "eia", "PET.RBRTE.D", "USD", "USD/barrel", expected_delay_seconds=86400, coverage_status="PARTIAL", reliability=None, source_reference="EIA daily Europe Brent spot price; official source: https://www.eia.gov/opendata/petroleum_dashboard.php."),
    Instrument("eia_henry_hub_spot", "energy", "HENRY_HUB_SPOT", "Henry Hub daily natural gas spot price", "spot", "price", "eia", "NG.RNGWHHD.D", "USD", "USD/MMBtu", expected_delay_seconds=86400, coverage_status="PARTIAL", reliability=None, source_reference="EIA daily Henry Hub natural gas spot price; official source: https://www.eia.gov/opendata/v1/embed.php?series_id=NG.RNGWHHD.D&type=chart."),
    Instrument("copper_future", "energy", "HG", "Copper futures continuous", "future", "price", "yahoo_finance", "HG=F", "USD", "USD/lb", reliability=None),
    Instrument("dxy_index", "forex", "DXY", "US Dollar Index", "index", "index_level", "yahoo_finance", "DX-Y.NYB", None, "index points", reliability=None),
    Instrument("eurusd", "forex", "EURUSD", "Euro / US Dollar", "fx_pair", "price", "yahoo_finance", "EURUSD=X", "USD", "USD per EUR", reliability=None),
    Instrument("gbpusd", "forex", "GBPUSD", "Pound / US Dollar", "fx_pair", "price", "yahoo_finance", "GBPUSD=X", "USD", "USD per GBP", reliability=None),
    Instrument("usdjpy", "forex", "USDJPY", "US Dollar / Japanese Yen", "fx_pair", "price", "yahoo_finance", "JPY=X", "JPY", "JPY per USD", reliability=None),
    Instrument("sp500", "equities", "SPX", "S&P 500 index", "index", "index_level", "yahoo_finance", "^GSPC", None, "index points", reliability=None),
    Instrument("nasdaq100", "equities", "NDX", "Nasdaq 100 index", "index", "index_level", "yahoo_finance", "^NDX", None, "index points", reliability=None),
    Instrument("dow30", "equities", "DJI", "Dow Jones Industrial Average", "index", "index_level", "yahoo_finance", "^DJI", None, "index points", reliability=None),
    Instrument("russell2000", "equities", "RUT", "Russell 2000 index", "index", "index_level", "yahoo_finance", "^RUT", None, "index points", reliability=None),
    Instrument("vix", "equities", "VIX", "CBOE Volatility Index", "index", "index_level", "yahoo_finance", "^VIX", None, "index points", reliability=None),
    Instrument("us10y", "macro", "US10Y_YAHOO_RAW", "US Treasury 10Y yield (Yahoo raw scale; disabled pending verified normalization)", "yield", "yield_percent", "yahoo_finance", "^TNX", None, "percent", coverage_status="DISABLED", reliability=None, source_reference="Disabled: Yahoo ^TNX raw scale must not be mistaken for percentage points; use FRED DGS10 instrument."),
    Instrument("fed_funds", "macro", "FEDFUNDS", "Federal funds effective rate", "macro", "macro_value", "fred", "FEDFUNDS", None, "percent", coverage_status="PARTIAL", reliability=None),
    Instrument("cpi", "macro", "CPIAUCSL", "Consumer Price Index", "macro", "macro_value", "fred", "CPIAUCSL", None, "index points", coverage_status="PARTIAL", reliability=None),
    Instrument("eia_crude_inventory", "macro", "WCESTUS1", "US commercial crude oil inventories", "inventory", "macro_value", "eia", "PET.WCESTUS1.W", None, "thousand barrels", coverage_status="PARTIAL", reliability=None),

    # FRED / ALFRED macro series. These remain unavailable until a free API key is configured.
    Instrument("us5y_fred", "macro", "US5Y", "US Treasury 5Y constant maturity yield", "yield", "yield_percent", "fred", "DGS5", None, "percent", coverage_status="PARTIAL", reliability=None),
    Instrument("us10y_fred", "macro", "US10Y_FRED", "US Treasury 10Y constant maturity yield", "yield", "yield_percent", "fred", "DGS10", None, "percent", coverage_status="PARTIAL", reliability=None),
    Instrument("us30y_fred", "macro", "US30Y", "US Treasury 30Y constant maturity yield", "yield", "yield_percent", "fred", "DGS30", None, "percent", coverage_status="PARTIAL", reliability=None),
    Instrument("unemployment_rate", "macro", "UNRATE", "US unemployment rate", "macro", "macro_value", "fred", "UNRATE", None, "percent", coverage_status="PARTIAL", reliability=None),
    Instrument("real_gdp", "macro", "GDPC1", "US real GDP", "macro", "macro_value", "fred", "GDPC1", "USD", "billions of chained 2017 dollars", coverage_status="PARTIAL", reliability=None),
    Instrument("pce_price_index", "macro", "PCEPI", "US PCE price index", "macro", "macro_value", "fred", "PCEPI", None, "index points", coverage_status="PARTIAL", reliability=None),
    # Priority individual equities. Registry accepts additional instruments without a fixed cap.
    Instrument("stock_nvda", "equities", "NVDA", "NVIDIA", "equity", "price", "yahoo_finance", "NVDA", "USD", "USD/share", reliability=None),
    Instrument("stock_msft", "equities", "MSFT", "Microsoft", "equity", "price", "yahoo_finance", "MSFT", "USD", "USD/share", reliability=None),
    Instrument("stock_aapl", "equities", "AAPL", "Apple", "equity", "price", "yahoo_finance", "AAPL", "USD", "USD/share", reliability=None),
    Instrument("stock_tsla", "equities", "TSLA", "Tesla", "equity", "price", "yahoo_finance", "TSLA", "USD", "USD/share", reliability=None),
    Instrument("stock_meta", "equities", "META", "Meta Platforms", "equity", "price", "yahoo_finance", "META", "USD", "USD/share", reliability=None),
    Instrument("stock_googl", "equities", "GOOGL", "Alphabet Class A", "equity", "price", "yahoo_finance", "GOOGL", "USD", "USD/share", reliability=None),
    Instrument("stock_amzn", "equities", "AMZN", "Amazon", "equity", "price", "yahoo_finance", "AMZN", "USD", "USD/share", reliability=None),
    Instrument("stock_coin", "equities", "COIN", "Coinbase", "equity", "price", "yahoo_finance", "COIN", "USD", "USD/share", reliability=None),
    Instrument("stock_mstr", "equities", "MSTR", "Strategy", "equity", "price", "yahoo_finance", "MSTR", "USD", "USD/share", reliability=None),
    Instrument("stock_mara", "equities", "MARA", "MARA Holdings", "equity", "price", "yahoo_finance", "MARA", "USD", "USD/share", reliability=None),
    Instrument("stock_riot", "equities", "RIOT", "Riot Platforms", "equity", "price", "yahoo_finance", "RIOT", "USD", "USD/share", reliability=None),
    Instrument("stock_amd", "equities", "AMD", "Advanced Micro Devices", "equity", "price", "yahoo_finance", "AMD", "USD", "USD/share", reliability=None),
    Instrument("stock_tsm", "equities", "TSM", "Taiwan Semiconductor ADR", "equity", "price", "yahoo_finance", "TSM", "USD", "USD/share", reliability=None),
    Instrument("stock_asml", "equities", "ASML", "ASML Holding ADR", "equity", "price", "yahoo_finance", "ASML", "USD", "USD/share", reliability=None),
    Instrument("stock_xom", "equities", "XOM", "Exxon Mobil", "equity", "price", "yahoo_finance", "XOM", "USD", "USD/share", reliability=None),
    Instrument("stock_cvx", "equities", "CVX", "Chevron", "equity", "price", "yahoo_finance", "CVX", "USD", "USD/share", reliability=None),
    Instrument("stock_nem", "equities", "NEM", "Newmont", "equity", "price", "yahoo_finance", "NEM", "USD", "USD/share", reliability=None),
    Instrument("stock_gold", "equities", "GOLD", "Barrick Mining", "equity", "price", "yahoo_finance", "GOLD", "USD", "USD/share", reliability=None),
    Instrument("stock_fcx", "equities", "FCX", "Freeport-McMoRan", "equity", "price", "yahoo_finance", "FCX", "USD", "USD/share", reliability=None),
    Instrument("stock_ccj", "equities", "CCJ", "Cameco", "equity", "price", "yahoo_finance", "CCJ", "USD", "USD/share", reliability=None),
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
