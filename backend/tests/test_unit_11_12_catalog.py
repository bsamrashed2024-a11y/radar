from radar.b04.catalog import (
    ANALYSIS_SCHOOLS,
    SCHOOL_CATALOG_STATE,
    STRATEGY_CATALOG_STATE,
    STRATEGY_TEMPLATES,
    find_school,
    find_strategy,
)


EXPECTED_SCHOOL_IDS = {
    "DOW_TREND",
    "ELLIOTT_WAVE",
    "WYCKOFF",
    "GANN_GEOMETRY",
    "FIBONACCI_RETRACEMENT",
    "FIBONACCI_EXTENSION",
    "CLASSICAL_CHART_PATTERNS",
    "CANDLESTICK_PATTERNS",
    "PRICE_ACTION",
    "TREND_CHANNELS",
    "VOLUME_PROFILE",
    "MARKET_PROFILE_TPO",
    "VWAP_AUCTION",
    "ORDER_FLOW_IMBALANCE",
    "FOOTPRINT_DELTA",
    "LIQUIDITY_SWEEP",
    "SUPPLY_DEMAND_ZONES",
    "SUPPORT_RESISTANCE",
    "CLASSICAL_MOMENTUM",
    "RSI_REGIME",
    "MACD_TREND",
    "ADX_TREND_STRENGTH",
    "ICHIMOKU_CLOUD",
    "BOLLINGER_VOLATILITY",
    "ATR_VOLATILITY",
    "KELTNER_CHANNEL",
    "STOCHASTIC_CYCLE",
    "CCI_CYCLE",
    "STATISTICAL_MEAN_REVERSION",
    "LINEAR_REGRESSION",
    "CORRELATION_REGIME",
    "COINTEGRATION",
    "PAIRS_STATISTICAL",
    "FACTOR_MOMENTUM",
    "VOLATILITY_REGIME",
    "MARKOV_REGIME",
    "FRACTAL_MARKET",
    "SPECTRAL_CYCLE",
    "MARKET_BREADTH",
    "INTERMARKET_RELATIVE_STRENGTH",
    "SEASONALITY",
    "MACRO_REGIME",
    "EVENT_DRIVEN",
    "SENTIMENT_EXTREMES",
    "FEAR_GREED_CONTEXT",
    "ONCHAIN_FLOW",
    "WHALE_ACTIVITY",
    "DERIVATIVES_POSITIONING",
    "LIQUIDITY_MICROSTRUCTURE",
    "MULTI_TIMEFRAME_CONFLUENCE",
}

EXPECTED_STRATEGY_IDS = {
    "TREND_PULLBACK",
    "BREAKOUT_RETEST",
    "RANGE_MEAN_REVERSION",
    "MOMENTUM_CONTINUATION",
    "VOLATILITY_SQUEEZE_EXPANSION",
    "VWAP_RECLAIM",
    "ICHIMOKU_TREND",
    "RSI_DIVERGENCE_REVERSAL",
    "SUPPORT_RESISTANCE_REACTION",
    "MULTI_TIMEFRAME_ALIGNMENT",
    "FUNDING_OI_EXTREME",
    "PAIRS_SPREAD_REVERSION",
}


def test_analysis_school_catalog_has_exact_50_unique_stable_ids():
    ids = [item.id for item in ANALYSIS_SCHOOLS]
    assert len(ids) == 50
    assert len(set(ids)) == 50
    assert set(ids) == EXPECTED_SCHOOL_IDS
    assert SCHOOL_CATALOG_STATE == "CATALOG_ONLY_DISABLED"


def test_strategy_catalog_has_exact_12_unique_stable_ids():
    ids = [item.id for item in STRATEGY_TEMPLATES]
    assert len(ids) == 12
    assert len(set(ids)) == 12
    assert set(ids) == EXPECTED_STRATEGY_IDS
    assert STRATEGY_CATALOG_STATE == "DEPENDENCY_GATED_DISABLED"


def test_catalog_entries_are_immutable_and_have_no_executable_rules():
    for entry in (*ANALYSIS_SCHOOLS, *STRATEGY_TEMPLATES):
        assert entry.id
        assert entry.display_name
        assert entry.category
        assert entry.enabled is False
        assert not hasattr(entry, "formula")
        assert not hasattr(entry, "entry_rule")
        assert not hasattr(entry, "exit_rule")
        assert not hasattr(entry, "risk_defaults")


def test_catalog_lookup_is_exact_and_unknown_ids_fail_closed():
    assert find_school("DOW_TREND") is not None
    assert find_school("dow_trend") is None
    assert find_school("UNKNOWN") is None
    assert find_strategy("TREND_PULLBACK") is not None
    assert find_strategy("UNKNOWN") is None
