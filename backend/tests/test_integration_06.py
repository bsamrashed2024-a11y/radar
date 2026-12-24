"""Optional live connectivity checks for Unit 06 market data sources.

Run only with RADAR_RUN_LIVE_MARKET_TESTS=1. These tests never run in the
offline/mock suite and skip cleanly when a provider credential is absent.
"""
import os
import pytest

from radar.markets.source_yahoo import YahooSource
from radar.markets.source_fred import FredSource
from radar.markets.source_eia import EiaSource, SourceUnavailable as EiaUnavailable

pytestmark = pytest.mark.integration

RUN_LIVE = os.getenv("RADAR_RUN_LIVE_MARKET_TESTS") == "1"
pytestmark = [pytest.mark.integration, pytest.mark.skipif(
    not RUN_LIVE, reason="set RADAR_RUN_LIVE_MARKET_TESTS=1 to enable live checks"
)]


@pytest.mark.parametrize("symbol", [
    "XAUUSD=X", "GC=F", "XAGUSD=X", "DX-Y.NYB", "^GSPC", "NVDA",
])
def test_live_yahoo_chart(symbol):
    source = YahooSource()
    try:
        result = source.fetch_chart(symbol, interval="1d", range_="5d")
        assert result["source_id"] == "yahoo_finance"
        assert result["price"] > 0
        assert result["source_ts"]
        assert result["fetch_latency_ms"] >= 0
    finally:
        source.close()


@pytest.mark.parametrize("series_id", ["DGS10", "CPIAUCSL", "UNRATE"])
def test_live_fred_series(series_id):
    if not os.getenv("FRED_API_KEY"):
        pytest.skip("FRED_API_KEY is not configured")
    source = FredSource()
    try:
        result = source.fetch_observations(series_id, observation_start="2020-01-01")
        assert result["source_id"] == "fred"
        assert result["observations"]
        assert all(row["observation_date"] and isinstance(row["value"], float)
                   for row in result["observations"])
    finally:
        source.close()


def test_live_eia_crude_inventory_series():
    if not os.getenv("EIA_API_KEY"):
        pytest.skip("EIA_API_KEY is not configured")
    source = EiaSource()
    try:
        result = source.fetch_series("PET.WCESTUS1.W")
        assert result["source_id"] == "eia"
        assert result["observations"]
        assert all(row["observation_date"] and isinstance(row["value"], float)
                   for row in result["observations"])
    finally:
        source.close()
