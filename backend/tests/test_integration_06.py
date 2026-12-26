"""Optional live connectivity checks for Unit 06 market data sources.

Run only with RADAR_RUN_LIVE_MARKET_TESTS=1. These tests never run in the
offline/mock suite and skip cleanly when a provider credential is absent.
"""
import os
import pytest

from radar.markets.source_yahoo import YahooSource, SourceUnavailable as YahooUnavailable
from radar.markets.source_fred import FredSource
from radar.markets.source_eia import EiaSource
from radar.markets.source_goldprice import GoldPriceSource, SourceUnavailable as GoldPriceUnavailable
from radar.markets.source_metalcharts import MetalChartsSource, SourceUnavailable as MetalChartsUnavailable

pytestmark = pytest.mark.integration
RUN_LIVE = os.getenv("RADAR_RUN_LIVE_MARKET_TESTS") == "1"
pytestmark = [pytest.mark.integration, pytest.mark.skipif(
    not RUN_LIVE, reason="set RADAR_RUN_LIVE_MARKET_TESTS=1 to enable live checks"
)]


# Live-verified Yahoo symbols. Gold/silver futures remain futures; they are not
# substitutes for the separately configured delayed Goldprice.dev spot feed.
@pytest.mark.parametrize("symbol", [
    "GC=F", "DX-Y.NYB", "^GSPC", "NVDA",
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


# Probe each Yahoo spot candidate separately. A real 404 is reported as an
# explicit skip (not converted into a quote or a passing availability check).
# If Yahoo begins returning data, fail until instrument identity/units are
# independently verified and registry coverage is deliberately updated.
@pytest.mark.parametrize("symbol", ["XAUUSD=X", "XAGUSD=X"])
def test_live_yahoo_spot_candidate_requires_verified_adapter(symbol):
    source = YahooSource()
    try:
        try:
            source.fetch_chart(symbol, interval="1d", range_="5d")
        except YahooUnavailable as exc:
            if "http_status_404" in str(exc):
                pytest.skip(
                    f"Yahoo returned HTTP 404 for {symbol}; Goldprice.dev remains the separate delayed spot source"
                )
            raise
        pytest.fail(
            f"Yahoo returned data for {symbol}; verify identity, currency and units before changing the Goldprice.dev spot mapping"
        )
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


@pytest.mark.parametrize("symbol", [
    "XAU-USD-SPOT", "XAG-USD-SPOT", "XPT-USD-SPOT", "XPD-USD-SPOT", "HG-USD-SPOT",
])
def test_live_goldprice_delayed_spot_feed(symbol):
    source = GoldPriceSource()
    try:
        try:
            result = source.fetch_spot(symbol)
        except GoldPriceUnavailable as exc:
            # A stale provider quote is not an adapter success or a fresh quote.
            # Treat it as unavailable for this point-in-time probe, preserving
            # the stale-data guard and making the unverified status explicit.
            if "goldprice_stale_data" in str(exc):
                pytest.skip(f"Goldprice.dev returned stale data for {symbol}; freshness remains UNVERIFIED")
            raise
        assert result["source_id"] == "goldprice_dev"
        assert result["price"] > 0
        assert result["source_ts"] and result["received_at"]
        assert result["delayed_minutes"] == 15
        assert result["is_realtime"] is False
        assert result["attribution_url"] == "https://goldprice.dev"
    finally:
        source.close()


@pytest.mark.parametrize("series_id", [
    "PET.WGTSTUS1.W", "PET.WDISTUS1.W",
    "PET.WCRFPUS2.W", "NG.NW2_EPG0_SWO_R48_BCF.W",
    "PET.RWTC.D", "PET.RBRTE.D", "NG.RNGWHHD.D",
])
def test_live_eia_additional_energy_series(series_id):
    if not os.getenv("EIA_API_KEY"):
        pytest.skip("EIA_API_KEY is not configured")
    source = EiaSource()
    try:
        result = source.fetch_series(series_id)
        assert result["source_id"] == "eia"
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


@pytest.mark.parametrize("symbol", ["XAU-USD-SPOT", "XAG-USD-SPOT", "XPT-USD-SPOT", "XPD-USD-SPOT", "HG-USD-SPOT"])
def test_live_metalcharts_spot(symbol):
    if not os.getenv("METALCHARTS_API_KEY") and not symbol.startswith("XAU-"):
        pytest.skip("METALCHARTS_API_KEY is not configured; only keyless XAU is supported")
    source = MetalChartsSource()
    try:
        result = source.fetch_spot(symbol)
        assert result["source_id"] == "metalcharts"
        assert result["price"] > 0 and result["source_ts"] and result["received_at"]
        assert result["is_realtime"] is False
        assert result["attribution_url"] == "https://metalcharts.org"
    finally:
        source.close()
