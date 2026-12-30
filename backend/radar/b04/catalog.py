"""Disabled declarative catalogs for Units 11 and 12.

This is catalog-only preparation. It contains no formulas, entry/exit rules,
risk defaults, signal execution, persistence, API or data-source adapters.
Runtime enablement is dependency-gated on accepted Units 10, 11 and 13.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CatalogEntry:
    id: str
    display_name: str
    category: str
    enabled: bool = False


ANALYSIS_SCHOOLS: tuple[CatalogEntry, ...] = (
    CatalogEntry("DOW_TREND", "Dow trend and market structure", "price_structure"),
    CatalogEntry("ELLIOTT_WAVE", "Elliott wave structure", "price_structure"),
    CatalogEntry("WYCKOFF", "Wyckoff phases", "price_structure"),
    CatalogEntry("GANN_GEOMETRY", "Gann geometry", "price_structure"),
    CatalogEntry("FIBONACCI_RETRACEMENT", "Fibonacci retracement", "price_structure"),
    CatalogEntry("FIBONACCI_EXTENSION", "Fibonacci extension", "price_structure"),
    CatalogEntry("CLASSICAL_CHART_PATTERNS", "Classical chart patterns", "price_structure"),
    CatalogEntry("CANDLESTICK_PATTERNS", "Candlestick patterns", "price_structure"),
    CatalogEntry("PRICE_ACTION", "Price action", "price_structure"),
    CatalogEntry("TREND_CHANNELS", "Trend channels", "price_structure"),
    CatalogEntry("VOLUME_PROFILE", "Volume profile", "volume_orderflow"),
    CatalogEntry("MARKET_PROFILE_TPO", "Market profile TPO", "volume_orderflow"),
    CatalogEntry("VWAP_AUCTION", "VWAP auction context", "volume_orderflow"),
    CatalogEntry("ORDER_FLOW_IMBALANCE", "Order-flow imbalance", "volume_orderflow"),
    CatalogEntry("FOOTPRINT_DELTA", "Footprint delta", "volume_orderflow"),
    CatalogEntry("LIQUIDITY_SWEEP", "Liquidity sweep candidates", "volume_orderflow"),
    CatalogEntry("SUPPLY_DEMAND_ZONES", "Supply and demand zones", "volume_orderflow"),
    CatalogEntry("SUPPORT_RESISTANCE", "Support and resistance", "volume_orderflow"),
    CatalogEntry("CLASSICAL_MOMENTUM", "Classical momentum", "indicators_momentum"),
    CatalogEntry("RSI_REGIME", "RSI regime", "indicators_momentum"),
    CatalogEntry("MACD_TREND", "MACD trend", "indicators_momentum"),
    CatalogEntry("ADX_TREND_STRENGTH", "ADX trend strength", "indicators_momentum"),
    CatalogEntry("ICHIMOKU_CLOUD", "Ichimoku cloud", "indicators_momentum"),
    CatalogEntry("BOLLINGER_VOLATILITY", "Bollinger volatility", "indicators_momentum"),
    CatalogEntry("ATR_VOLATILITY", "ATR volatility", "indicators_momentum"),
    CatalogEntry("KELTNER_CHANNEL", "Keltner channel", "indicators_momentum"),
    CatalogEntry("STOCHASTIC_CYCLE", "Stochastic cycle", "indicators_momentum"),
    CatalogEntry("CCI_CYCLE", "CCI cycle", "indicators_momentum"),
    CatalogEntry("STATISTICAL_MEAN_REVERSION", "Statistical mean reversion", "quantitative"),
    CatalogEntry("LINEAR_REGRESSION", "Linear regression", "quantitative"),
    CatalogEntry("CORRELATION_REGIME", "Correlation regime", "quantitative"),
    CatalogEntry("COINTEGRATION", "Cointegration", "quantitative"),
    CatalogEntry("PAIRS_STATISTICAL", "Statistical pairs", "quantitative"),
    CatalogEntry("FACTOR_MOMENTUM", "Factor momentum", "quantitative"),
    CatalogEntry("VOLATILITY_REGIME", "Volatility regime", "quantitative"),
    CatalogEntry("MARKOV_REGIME", "Markov regime", "quantitative"),
    CatalogEntry("FRACTAL_MARKET", "Fractal market diagnostics", "quantitative"),
    CatalogEntry("SPECTRAL_CYCLE", "Spectral cycle diagnostics", "quantitative"),
    CatalogEntry("MARKET_BREADTH", "Market breadth", "context_sentiment"),
    CatalogEntry("INTERMARKET_RELATIVE_STRENGTH", "Intermarket relative strength", "context_sentiment"),
    CatalogEntry("SEASONALITY", "Seasonality", "context_sentiment"),
    CatalogEntry("MACRO_REGIME", "Macro regime", "context_sentiment"),
    CatalogEntry("EVENT_DRIVEN", "Event-driven context", "context_sentiment"),
    CatalogEntry("SENTIMENT_EXTREMES", "Sentiment extremes", "context_sentiment"),
    CatalogEntry("FEAR_GREED_CONTEXT", "Fear and greed context", "context_sentiment"),
    CatalogEntry("ONCHAIN_FLOW", "On-chain flow", "context_sentiment"),
    CatalogEntry("WHALE_ACTIVITY", "Whale activity", "context_sentiment"),
    CatalogEntry("DERIVATIVES_POSITIONING", "Derivatives positioning", "context_sentiment"),
    CatalogEntry("LIQUIDITY_MICROSTRUCTURE", "Liquidity microstructure", "context_sentiment"),
    CatalogEntry("MULTI_TIMEFRAME_CONFLUENCE", "Multi-timeframe confluence", "context_sentiment"),
)

STRATEGY_TEMPLATES: tuple[CatalogEntry, ...] = (
    CatalogEntry("TREND_PULLBACK", "Trend pullback", "trend"),
    CatalogEntry("BREAKOUT_RETEST", "Breakout retest", "breakout"),
    CatalogEntry("RANGE_MEAN_REVERSION", "Range mean reversion", "mean_reversion"),
    CatalogEntry("MOMENTUM_CONTINUATION", "Momentum continuation", "momentum"),
    CatalogEntry("VOLATILITY_SQUEEZE_EXPANSION", "Volatility squeeze expansion", "volatility"),
    CatalogEntry("VWAP_RECLAIM", "VWAP reclaim", "vwap"),
    CatalogEntry("ICHIMOKU_TREND", "Ichimoku trend", "trend"),
    CatalogEntry("RSI_DIVERGENCE_REVERSAL", "RSI divergence reversal", "reversal"),
    CatalogEntry("SUPPORT_RESISTANCE_REACTION", "Support resistance reaction", "price_structure"),
    CatalogEntry("MULTI_TIMEFRAME_ALIGNMENT", "Multi-timeframe alignment", "multi_timeframe"),
    CatalogEntry("FUNDING_OI_EXTREME", "Funding and open-interest extreme", "derivatives"),
    CatalogEntry("PAIRS_SPREAD_REVERSION", "Pairs spread reversion", "pairs"),
)

SCHOOL_CATALOG_STATE = "CATALOG_ONLY_DISABLED"
STRATEGY_CATALOG_STATE = "DEPENDENCY_GATED_DISABLED"


def find_school(school_id: str) -> CatalogEntry | None:
    return next((item for item in ANALYSIS_SCHOOLS if item.id == school_id), None)


def find_strategy(strategy_id: str) -> CatalogEntry | None:
    return next((item for item in STRATEGY_TEMPLATES if item.id == strategy_id), None)
