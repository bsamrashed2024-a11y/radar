"""Unit 06 — deterministic offline tests. No external network calls are made."""
import sqlite3
import traceback
from datetime import datetime, timedelta, timezone

import httpx
import pytest

from radar.db.migrations import apply_migrations
from radar.markets.instrument_registry import Instrument, InstrumentRegistry, DEFAULT_INSTRUMENTS
from radar.markets.market_normalizer import normalize_observation, normalize_ohlcv_row, parse_utc
from radar.markets.market_data_repo import MarketDataRepo
from radar.markets.market_health import MarketHealth
from radar.markets.source_yahoo import YahooSource, SourceUnavailable as YahooUnavailable
from radar.markets.source_fred import FredSource, SourceUnavailable as FredUnavailable
from radar.markets.source_eia import EiaSource, SourceUnavailable as EiaUnavailable
from radar.markets.source_goldprice import GoldPriceSource, SourceUnavailable as GoldPriceUnavailable
from radar.markets.source_metalcharts import MetalChartsSource, SourceUnavailable as MetalChartsUnavailable
from radar.markets.market_engine import MarketEngine, MarketScheduler


@pytest.fixture
def db():
    conn = sqlite3.connect(":memory:", isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    yield conn
    conn.close()


def instrument(**kwargs):
    values = dict(id="sample", market_type="metals", symbol="XAUUSD",
                  name="Gold spot", instrument_type="spot", price_type="price",
                  source_id="yahoo_finance", source_symbol="XAUUSD=X")
    values.update(kwargs)
    return Instrument(**values)


# Registry — 8 cases
def test_registry_default_has_expected_market_families():
    registry = InstrumentRegistry()
    assert {i.market_type for i in registry.all()} == {"metals", "energy", "forex", "equities", "macro"}
    assert registry.get("us10y").coverage_status == "DISABLED"
    assert registry.get("gold_spot").coverage_status == "PARTIAL"
    assert registry.get("silver_spot").coverage_status == "PARTIAL"
    assert registry.get("gold_spot").source_id == "metalcharts"
    assert registry.get("gold_spot").expected_delay_seconds is None
    assert all(registry.get(item).expected_delay_seconds is None for item in (
        "gold_spot", "silver_spot", "platinum_spot", "palladium_spot", "copper_spot",
    ))
    assert registry.get("silver_spot").source_symbol == "XAG-USD-SPOT"
    assert registry.get("platinum_spot").source_symbol == "XPT-USD-SPOT"
    assert registry.get("palladium_spot").source_symbol == "XPD-USD-SPOT"
    assert registry.get("copper_spot").source_symbol == "HG-USD-SPOT"
    assert registry.get("eia_gasoline_inventory").source_symbol == "PET.WGTSTUS1.W"
    assert registry.get("eia_distillate_inventory").source_symbol == "PET.WDISTUS1.W"
    assert registry.get("eia_crude_production").source_symbol == "PET.WCRFPUS2.W"
    assert registry.get("eia_natural_gas_storage").source_symbol == "NG.NW2_EPG0_SWO_R48_BCF.W"
    assert registry.get("eia_wti_spot").source_symbol == "PET.RWTC.D"
    assert registry.get("eia_brent_spot").source_symbol == "PET.RBRTE.D"
    assert registry.get("eia_henry_hub_spot").source_symbol == "NG.RNGWHHD.D"
    assert all(registry.get(item).expected_delay_seconds == 86400 for item in (
        "eia_wti_spot", "eia_brent_spot", "eia_henry_hub_spot",
    ))
    assert all(registry.get(item).expected_delay_seconds == 604800 for item in (
        "eia_gasoline_inventory", "eia_distillate_inventory",
        "eia_crude_production", "eia_natural_gas_storage",
    ))
    assert registry.get("gold_spot").instrument_type == "spot"
    assert registry.get("gold_future").instrument_type == "future"
    assert all(i.coverage_status == "PARTIAL" for i in registry.all()
               if i.source_id == "yahoo_finance"
               and i.coverage_status not in {"DISABLED", "ADAPTER_REQUIRED"})
    assert all(i.reliability is None for i in registry.all()
               if i.source_id in {"yahoo_finance", "fred", "eia"})
    assert registry.get("stock_gold").name == "Barrick Mining"
    assert registry.get("fed_funds").quote_currency is None
    assert registry.get("dxy_index").quote_currency is None
    assert registry.get("us10y").quote_currency is None


def test_registry_ids_are_unique():
    assert len({i.id for i in DEFAULT_INSTRUMENTS}) == len(DEFAULT_INSTRUMENTS)


def test_registry_rejects_duplicate_ids():
    with pytest.raises(ValueError, match="duplicate_instrument_id"):
        InstrumentRegistry([instrument(), instrument(symbol="XAGUSD")])


def test_registry_rejects_duplicate_market_identity():
    with pytest.raises(ValueError, match="duplicate_instrument_identity"):
        InstrumentRegistry([instrument(), instrument(id="other")])


def test_registry_rejects_out_of_range_reliability():
    with pytest.raises(ValueError, match="invalid_reliability"):
        InstrumentRegistry([instrument(reliability=1.5)])


def test_registry_rejects_negative_expected_delay():
    with pytest.raises(ValueError, match="invalid_expected_delay"):
        InstrumentRegistry([instrument(expected_delay_seconds=-1)])


def test_registry_market_filter_is_exact():
    assert all(i.market_type == "forex" for i in InstrumentRegistry().by_market("forex"))


def test_registry_source_filter_is_exact():
    assert all(i.source_id == "fred" for i in InstrumentRegistry().by_source("fred"))


# Normalizer — 6 cases
def test_parse_utc_converts_offset_to_utc():
    assert parse_utc("2026-01-01T03:00:00+03:00").hour == 0


def test_parse_utc_rejects_naive_timestamp():
    with pytest.raises(ValueError, match="naive_timestamp_rejected"):
        parse_utc("2026-01-01T00:00:00")


def test_normalizer_calculates_data_age_separately():
    row = normalize_observation({"source_ts": "2026-01-01T00:00:00Z"},
                                received_at="2026-01-01T00:00:10Z")
    assert row["data_age_seconds"] == 10
    assert row["clock_skew_suspected"] is False


def test_normalizer_flags_future_source_clock_skew():
    row = normalize_observation({"source_ts": "2026-01-01T00:00:20Z"},
                                received_at="2026-01-01T00:00:00Z")
    assert row["data_age_seconds"] is None
    assert row["clock_skew_suspected"] is True


def test_normalizer_accepts_small_future_skew_within_tolerance():
    row = normalize_observation({"source_ts": "2026-01-01T00:00:02Z"},
                                received_at="2026-01-01T00:00:00Z")
    assert row["clock_skew_suspected"] is False


def test_ohlcv_normalizer_rejects_invalid_high_low():
    with pytest.raises(ValueError, match="ohlcv_invalid_ohlc_relationship"):
        normalize_ohlcv_row({"open": 10, "high": 8, "low": 9, "close": 10})
    with pytest.raises(ValueError, match="ohlcv_non_finite_price"):
        normalize_ohlcv_row({"open": 10, "high": float("nan"), "low": 9, "close": 10})


# Yahoo — 10 cases
def yahoo_payload():
    return {"chart": {"result": [{
        "meta": {"regularMarketPrice": 2100.0, "regularMarketTime": 1767225600, "currency": "USD"},
        "timestamp": [1767225600],
        "indicators": {"quote": [{"open": [2090], "high": [2110], "low": [2080],
                                  "close": [2100], "volume": [100]}]},
    }], "error": None}}


def yahoo_client(status=200, payload=None):
    def handler(request):
        return httpx.Response(status, json=payload if payload is not None else yahoo_payload())
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_yahoo_parses_price():
    data = YahooSource(client=yahoo_client()).fetch_chart("GC=F")
    assert data["price"] == 2100.0


def test_yahoo_preserves_source_symbol():
    assert YahooSource(client=yahoo_client()).fetch_chart("GC=F")["symbol"] == "GC=F"


def test_yahoo_marks_feed_not_guaranteed_realtime():
    assert YahooSource(client=yahoo_client()).fetch_chart("GC=F")["is_realtime"] is False


def test_yahoo_parses_ohlcv_candles():
    candle = YahooSource(client=yahoo_client()).fetch_chart("GC=F")["candles"][0]
    assert (candle["open"], candle["high"], candle["low"], candle["close"]) == (2090, 2110, 2080, 2100)


def test_yahoo_uses_utc_source_timestamp():
    ts = YahooSource(client=yahoo_client()).fetch_chart("GC=F")["source_ts"]
    assert ts.endswith("Z")


def test_yahoo_rate_limit_is_explicit():
    with pytest.raises(YahooUnavailable, match="rate_limited"):
        YahooSource(client=yahoo_client(status=429)).fetch_chart("GC=F")


def test_yahoo_http_error_is_wrapped():
    with pytest.raises(YahooUnavailable, match="request_failed"):
        YahooSource(client=yahoo_client(status=503)).fetch_chart("GC=F")


def test_yahoo_http_404_preserves_explicit_status():
    with pytest.raises(YahooUnavailable, match="yahoo_request_failed:http_status_404"):
        YahooSource(client=yahoo_client(status=404)).fetch_chart("XAUUSD=X")


def test_yahoo_empty_result_is_rejected():
    payload = {"chart": {"result": [], "error": None}}
    with pytest.raises(YahooUnavailable, match="no_chart_data"):
        YahooSource(client=yahoo_client(payload=payload)).fetch_chart("GC=F")


def test_yahoo_missing_price_is_rejected():
    payload = {"chart": {"result": [{"meta": {}, "timestamp": [], "indicators": {}}], "error": None}}
    with pytest.raises(YahooUnavailable, match="missing_price"):
        YahooSource(client=yahoo_client(payload=payload)).fetch_chart("GC=F")


def test_yahoo_requests_chart_endpoint_with_interval():
    seen = {}
    def handler(request):
        seen["path"] = request.url.path
        seen["interval"] = request.url.params["interval"]
        return httpx.Response(200, json=yahoo_payload())
    YahooSource(client=httpx.Client(transport=httpx.MockTransport(handler))).fetch_chart("GC=F", interval="1h")
    assert seen["path"].endswith("/GC=F") and seen["interval"] == "1h"


# Goldprice.dev free delayed spot metals — 10 cases
def goldprice_payload(row=None, delay=15):
    return {
        "symbols": [row or {
            "symbol": "XAU", "quote_currency": "USD", "unit": "troy_ounce",
            "contract_type": "spot", "price": "4164.22", "is_stale": False,
            "computed_at": (datetime.now(timezone.utc) - timedelta(minutes=16)).isoformat(timespec="milliseconds"),
        }],
        "delayed_minutes": delay,
    }


def goldprice_client(status=200, payload=None, seen=None):
    def handler(request):
        if seen is not None:
            seen["path"] = request.url.path
            seen["symbol"] = request.url.params.get("symbol")
        return httpx.Response(status, json=payload if payload is not None else goldprice_payload())
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_goldprice_parses_spot_quote_as_delayed_and_non_realtime():
    payload = goldprice_payload()
    data = GoldPriceSource(client=goldprice_client(payload=payload)).fetch_spot("XAU-USD-SPOT")
    assert data["source_id"] == "goldprice_dev"
    assert data["price"] == 4164.22
    assert data["delayed_minutes"] == 15
    assert data["is_realtime"] is False
    assert data["source_ts"].endswith("Z")
    assert data["attribution_url"] == "https://goldprice.dev"


def test_goldprice_reuses_recent_response_without_second_http_request():
    seen = []
    def handler(request):
        seen.append(request.url.params["symbol"])
        return httpx.Response(200, json=goldprice_payload())
    source = GoldPriceSource(client=httpx.Client(transport=httpx.MockTransport(handler)))
    first = source.fetch_spot("XAU-USD-SPOT")
    second = source.fetch_spot("XAU-USD-SPOT")
    assert first["cache_hit"] is False
    assert second["cache_hit"] is True
    assert first["received_at"] == second["received_at"]
    assert seen == ["XAU-USD-SPOT"]


def test_goldprice_does_not_serve_cache_after_source_freshness_expires():
    seen = []
    def handler(request):
        seen.append(request.url.params["symbol"])
        return httpx.Response(200, json=goldprice_payload())
    source = GoldPriceSource(client=httpx.Client(transport=httpx.MockTransport(handler)))
    first = source.fetch_spot("XAU-USD-SPOT")
    cached_at, cached_data = source._cache["XAU-USD-SPOT"]
    cached_data = {**cached_data, "source_ts": (
        datetime.now(timezone.utc) - timedelta(minutes=31)
    ).isoformat(timespec="milliseconds").replace("+00:00", "Z")}
    source._cache["XAU-USD-SPOT"] = (cached_at, cached_data)

    second = source.fetch_spot("XAU-USD-SPOT")
    assert first["cache_hit"] is False
    assert second["cache_hit"] is False
    assert len(seen) == 2


def test_goldprice_requests_exact_spot_symbol():
    seen = {}
    silver_row = {**goldprice_payload()["symbols"][0], "symbol": "XAG", "price": "50.25"}
    payload = goldprice_payload(silver_row)
    GoldPriceSource(client=goldprice_client(payload=payload, seen=seen)).fetch_spot("XAG-USD-SPOT")
    assert seen == {"path": "/v1/prices", "symbol": "XAG-USD-SPOT"}


def test_goldprice_rejects_stale_quote():
    row = {**goldprice_payload()["symbols"][0], "is_stale": True}
    with pytest.raises(GoldPriceUnavailable, match="stale_data"):
        GoldPriceSource(client=goldprice_client(payload=goldprice_payload(row))).fetch_spot("XAU-USD-SPOT")


def test_goldprice_rejects_non_spot_contract():
    row = {**goldprice_payload()["symbols"][0], "contract_type": "future"}
    with pytest.raises(GoldPriceUnavailable, match="contract_type_mismatch"):
        GoldPriceSource(client=goldprice_client(payload=goldprice_payload(row))).fetch_spot("XAU-USD-SPOT")


def test_goldprice_rejects_wrong_quote_unit():
    row = {**goldprice_payload()["symbols"][0], "unit": "gram"}
    with pytest.raises(GoldPriceUnavailable, match="quote_unit_mismatch"):
        GoldPriceSource(client=goldprice_client(payload=goldprice_payload(row))).fetch_spot("XAU-USD-SPOT")


def test_goldprice_rejects_unexpected_delay():
    with pytest.raises(GoldPriceUnavailable, match="unexpected_delay"):
        GoldPriceSource(client=goldprice_client(payload=goldprice_payload(delay=0))).fetch_spot("XAU-USD-SPOT")


def test_goldprice_rejects_non_finite_or_non_positive_price():
    row = {**goldprice_payload()["symbols"][0], "price": "NaN"}
    with pytest.raises(GoldPriceUnavailable, match="invalid_price"):
        GoldPriceSource(client=goldprice_client(payload=goldprice_payload(row))).fetch_spot("XAU-USD-SPOT")


def test_goldprice_rejects_old_computed_at_even_if_provider_says_not_stale():
    old_time = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    row = {**goldprice_payload()["symbols"][0], "computed_at": old_time, "is_stale": False}
    with pytest.raises(GoldPriceUnavailable, match="stale_data"):
        GoldPriceSource(client=goldprice_client(payload=goldprice_payload(row))).fetch_spot("XAU-USD-SPOT")


def test_goldprice_rejects_future_provider_timestamp():
    future_time = (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat()
    row = {**goldprice_payload()["symbols"][0], "computed_at": future_time}
    with pytest.raises(GoldPriceUnavailable, match="future_source_timestamp"):
        GoldPriceSource(client=goldprice_client(payload=goldprice_payload(row))).fetch_spot("XAU-USD-SPOT")


def test_goldprice_rejects_naive_provider_timestamp():
    row = {**goldprice_payload()["symbols"][0], "computed_at": "2026-10-19T12:45:06"}
    with pytest.raises(GoldPriceUnavailable, match="naive_source_timestamp"):
        GoldPriceSource(client=goldprice_client(payload=goldprice_payload(row))).fetch_spot("XAU-USD-SPOT")


def test_goldprice_rate_limit_is_explicit():
    with pytest.raises(GoldPriceUnavailable, match="rate_limited"):
        GoldPriceSource(client=goldprice_client(status=429)).fetch_spot("XAU-USD-SPOT")


def test_goldprice_http_403_is_not_inferred_as_geo_block():
    with pytest.raises(GoldPriceUnavailable, match="http_status_403"):
        GoldPriceSource(client=goldprice_client(status=403)).fetch_spot("XAU-USD-SPOT")


# FRED / ALFRED — 8 cases
def fred_client(status=200, payload=None, seen=None):
    def handler(request):
        if seen is not None:
            seen.update(dict(request.url.params))
        return httpx.Response(status, json=payload if payload is not None else {
            "observations": [{"date": "2025-01-01", "value": "3.5",
                              "realtime_start": "2025-01-02", "realtime_end": "9999-12-31"},
                             {"date": "2025-02-01", "value": "."}]})
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_fred_requires_api_key(monkeypatch):
    monkeypatch.setenv("FRED_API_KEY", "configured-test-key")
    with pytest.raises(FredUnavailable, match="api_key_missing"):
        FredSource(api_key="", client=fred_client()).fetch_observations("FEDFUNDS")


def test_fred_parses_numeric_observations():
    data = FredSource(api_key="test", client=fred_client()).fetch_observations("FEDFUNDS")
    assert data["observations"][0]["value"] == 3.5


def test_fred_skips_missing_observation_values():
    data = FredSource(api_key="test", client=fred_client()).fetch_observations("FEDFUNDS")
    assert len(data["observations"]) == 1


def test_alfred_vintage_date_is_sent_as_realtime_window_and_revision_mode():
    seen = {}
    FredSource(api_key="test", client=fred_client(seen=seen)).fetch_observations("GDP", vintage_date="2025-06-01")
    assert seen["realtime_start"] == seen["realtime_end"] == "2025-06-01"

    vintage_calls = []
    observation_calls = []
    def paged_handler(request):
        params = dict(request.url.params)
        offset = int(params["offset"])
        if request.url.path.endswith("/series/vintagedates"):
            vintage_calls.append(params)
            dates = ["2025-01-02", "2025-02-02"]
            return httpx.Response(200, json={
                "count": 2, "vintage_dates": dates[offset:offset + 1]
            })
        observation_calls.append(params)
        rows = [
            {"date": "2025-01-01", "GDP_20250102": "1.0", "GDP_20250202": "1.1"},
            {"date": "2025-02-01", "GDP_20250202": "2.0"},
        ]
        return httpx.Response(200, json={
            "count": 2, "observations": rows[offset:offset + 1]
        })

    source = FredSource(api_key="test", client=httpx.Client(
        transport=httpx.MockTransport(paged_handler)
    ))
    data = source.fetch_observations("GDP", include_vintages=True, vintage_start="2025-01-01")
    assert data["vintage_history"] is True and len(data["observations"]) == 3
    assert [call["offset"] for call in vintage_calls] == ["0", "1"]
    assert [call["offset"] for call in observation_calls] == ["0", "1"]
    assert observation_calls[0]["output_type"] == "3"
    assert observation_calls[0]["vintage_dates"] == "2025-01-02,2025-02-02"
    assert vintage_calls[0]["realtime_start"] == "2025-01-01"
    first_observation = [row for row in data["observations"]
                         if row["observation_date"] == "2025-01-01"]
    assert first_observation[0]["realtime_start"] == "2025-01-02"
    assert first_observation[0]["realtime_end"] == "2025-02-01"
    assert first_observation[1]["realtime_start"] == "2025-02-02"
    assert first_observation[1]["realtime_end"] == "9999-12-31"

    first_sync_params = {}
    def first_sync_handler(request):
        first_sync_params.update(dict(request.url.params))
        return httpx.Response(200, json={"count": 0, "vintage_dates": []})
    FredSource(api_key="test", client=httpx.Client(
        transport=httpx.MockTransport(first_sync_handler)
    )).fetch_observations("GDP", include_vintages=True)
    assert first_sync_params["realtime_start"] == "1776-07-04"


def test_fred_rate_limit_is_explicit():
    with pytest.raises(FredUnavailable, match="rate_limited"):
        FredSource(api_key="test", client=fred_client(status=429)).fetch_observations("FEDFUNDS")


def test_fred_http_failure_is_wrapped():
    with pytest.raises(FredUnavailable, match="request_failed"):
        FredSource(api_key="test", client=fred_client(status=503)).fetch_observations("FEDFUNDS")


def test_fred_http_failure_traceback_does_not_expose_api_key():
    secret = "private-fred-test-key"
    with pytest.raises(FredUnavailable) as captured:
        FredSource(api_key=secret, client=fred_client(status=503)).fetch_observations("FEDFUNDS")
    rendered = "".join(traceback.format_exception(captured.value))
    assert "http_status_503" in rendered
    assert secret not in rendered


def test_fred_rejects_error_payload_and_incomplete_pages():
    error_payload = {"error_code": 400, "error_message": "invalid request"}
    with pytest.raises(FredUnavailable, match="fred_invalid_response:payload"):
        FredSource(api_key="test", client=fred_client(payload=error_payload)).fetch_observations("GDP")

    def incomplete_handler(request):
        if request.url.params["offset"] == "0":
            return httpx.Response(200, json={"count": 2, "observations": [{"date": "2025-01-01", "value": "1"}]})
        return httpx.Response(200, json={"count": 2, "observations": []})

    client = httpx.Client(transport=httpx.MockTransport(incomplete_handler))
    with pytest.raises(FredUnavailable, match="fred_incomplete_response"):
        FredSource(api_key="test", client=client).fetch_observations("GDP")


def test_fred_retains_vintage_fields():
    obs = FredSource(api_key="test", client=fred_client()).fetch_observations("FEDFUNDS")["observations"][0]
    assert obs["realtime_start"] == "2025-01-02" and obs["realtime_end"] == "9999-12-31"


def test_fred_reports_source_identity():
    assert FredSource(api_key="test", client=fred_client()).fetch_observations("CPIAUCSL")["source_id"] == "fred"


# EIA — 6 cases
def eia_client(status=200, payload=None, seen=None):
    def handler(request):
        if seen is not None:
            seen["path"] = request.url.path
            seen.update(dict(request.url.params))
        return httpx.Response(status, json=payload if payload is not None else {
            "response": {"data": [{"period": "2025-01-01", "value": "420000", "units": "thousand barrels"}]}})
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_eia_requires_api_key(monkeypatch):
    monkeypatch.setenv("EIA_API_KEY", "configured-test-key")
    with pytest.raises(EiaUnavailable, match="api_key_missing"):
        EiaSource(api_key="", client=eia_client()).fetch_series("PET.WCESTUS1.W")


def test_eia_rejects_unknown_series_mapping():
    with pytest.raises(EiaUnavailable, match="mapping_required"):
        EiaSource(api_key="test", client=eia_client()).fetch_series("UNKNOWN")


def test_eia_parses_series_value():
    data = EiaSource(api_key="test", client=eia_client()).fetch_series("PET.WCESTUS1.W")
    assert data["observations"][0]["value"] == 420000
    assert data["observations"][0]["unit"] == "thousand barrels"


def test_eia_unit_mismatch_reports_provider_unit_without_credentials():
    secret = "private-eia-test-key"
    payload = {"response": {"data": [
        {"period": "2025-01-01", "value": "10", "units": "million barrels"}
    ]}}
    with pytest.raises(EiaUnavailable) as captured:
        EiaSource(api_key=secret, client=eia_client(payload=payload)).fetch_series("PET.WCESTUS1.W")
    rendered = "".join(traceback.format_exception(captured.value))
    assert "provider_unit='million barrels'" in rendered
    assert secret not in rendered


def test_eia_rate_limit_is_explicit():
    with pytest.raises(EiaUnavailable, match="rate_limited"):
        EiaSource(api_key="test", client=eia_client(status=429)).fetch_series("PET.WCESTUS1.W")


def test_eia_http_failure_traceback_does_not_expose_api_key():
    secret = "private-eia-test-key"
    with pytest.raises(EiaUnavailable) as captured:
        EiaSource(api_key=secret, client=eia_client(status=503)).fetch_series("PET.WCESTUS1.W")
    rendered = "".join(traceback.format_exception(captured.value))
    assert "http_status_503" in rendered
    assert secret not in rendered


@pytest.mark.parametrize("series_id,unit", [
    ("PET.WCESTUS1.W", "thousand barrels"),
    ("PET.WGTSTUS1.W", "thousand barrels"),
    ("PET.WDISTUS1.W", "thousand barrels"),
    ("PET.WCRFPUS2.W", "thousand barrels per day"),
    ("NG.NW2_EPG0_SWO_R48_BCF.W", "billion cubic feet"),
    ("PET.RWTC.D", "dollars per barrel"),
    ("PET.RBRTE.D", "dollars per barrel"),
    ("NG.RNGWHHD.D", "dollars per million Btu"),
])
def test_eia_uses_only_explicit_configured_v2_series_routes(series_id, unit):
    seen = {}
    payload = {"response": {"data": [
        {"period": "2025-01-01", "value": "10", "units": unit}
    ]}}
    EiaSource(api_key="test", client=eia_client(payload=payload, seen=seen)).fetch_series(series_id)
    assert f"/v2/seriesid/{series_id}" in seen["path"]


def test_eia_skips_non_numeric_values():
    payload = {"response": {"data": [
        {"period": "2025-01-01", "value": "NA"},
        {"period": "2025-01-02", "value": "nan"},
        {"period": "2025-01-03", "value": "inf"},
    ]}}
    data = EiaSource(api_key="test", client=eia_client(payload=payload)).fetch_series("PET.WCESTUS1.W")
    assert data["observations"] == []


def test_eia_rejects_invalid_observation_period():
    payload = {"response": {"data": [
        {"period": "not-a-date", "value": "10", "units": "thousand barrels"}
    ]}}
    with pytest.raises(EiaUnavailable, match="invalid_observation_period"):
        EiaSource(api_key="test", client=eia_client(payload=payload)).fetch_series("PET.WCESTUS1.W")


@pytest.mark.parametrize("series_id,provider_unit,canonical_unit", [
    ("PET.WCESTUS1.W", "MBBL", "thousand barrels"),
    ("PET.WGTSTUS1.W", "MBBL", "thousand barrels"),
    ("PET.WDISTUS1.W", "MBBL", "thousand barrels"),
    ("PET.WCRFPUS2.W", "MBBL/D", "thousand barrels per day"),
    ("NG.NW2_EPG0_SWO_R48_BCF.W", "BCF", "billion cubic feet"),
    ("PET.RWTC.D", "$/BBL", "USD/barrel"),
    ("PET.RBRTE.D", "$/BBL", "USD/barrel"),
    ("NG.RNGWHHD.D", "$/MMBTU", "USD/MMBtu"),
])
def test_eia_normalizes_observed_v2_unit_codes(series_id, provider_unit, canonical_unit):
    payload = {"response": {"data": [
        {"period": "2025-01-01", "value": "10", "units": provider_unit}
    ]}}
    data = EiaSource(api_key="test", client=eia_client(payload=payload)).fetch_series(series_id)
    assert data["observations"][0]["unit"] == canonical_unit


def test_eia_rejects_unexpected_observation_unit():
    payload = {"response": {"data": [
        {"period": "2025-01-01", "value": "10", "units": "dollars per barrel"}
    ]}}
    with pytest.raises(EiaUnavailable, match="unit_mismatch"):
        EiaSource(api_key="test", client=eia_client(payload=payload)).fetch_series("PET.WCESTUS1.W")


@pytest.mark.parametrize("payload", [[], {}, {"error": "provider error"}, {"response": {"data": {}}}])
def test_eia_rejects_malformed_response_envelopes(payload):
    with pytest.raises(EiaUnavailable, match="eia_invalid_response"):
        EiaSource(api_key="test", client=eia_client(payload=payload)).fetch_series("PET.WCESTUS1.W")


# Repository — 5 cases
def test_repo_sync_registry_is_idempotent(db):
    repo = MarketDataRepo(db)
    registry = InstrumentRegistry([instrument()])
    repo.sync_registry(registry)
    repo.sync_registry(registry)
    assert db.execute("SELECT COUNT(*) FROM external_instruments").fetchone()[0] == 1
    assert db.execute("SELECT COUNT(*) FROM external_markets").fetchone()[0] == 6


def test_repo_saves_quote_with_provenance(db):
    repo = MarketDataRepo(db)
    registry = InstrumentRegistry([instrument()])
    repo.sync_registry(registry)
    repo.save_quote("sample", {"source_id": "yahoo_finance", "source_ts": "2026-01-01T00:00:00Z",
                               "received_at": "2026-01-01T00:00:03Z", "price": 100,
                               "fetch_latency_ms": 25, "source_reliability": 0.7})
    with pytest.raises(ValueError, match="quote_invalid_price"):
        repo.save_quote("sample", {"source_id": "yahoo_finance",
                                   "source_ts": "2026-01-01T00:00:01Z", "price": float("nan")})
    row = db.execute("SELECT * FROM external_quotes").fetchone()
    assert row["data_age_seconds"] == 3 and row["fetch_latency_ms"] == 25


def test_repo_saves_ohlcv(db):
    repo = MarketDataRepo(db)
    repo.sync_registry(InstrumentRegistry([instrument()]))
    repo.save_ohlcv("sample", "yahoo_finance", "1d",
                    {"source_ts": "2026-01-01T00:00:00Z", "open": 10, "high": 12,
                     "low": 9, "close": 11, "volume": 50},
                    received_at="2026-01-01T00:00:01Z", fetch_latency_ms=15)
    assert db.execute("SELECT COUNT(*) FROM external_ohlcv").fetchone()[0] == 1


def test_repo_preserves_and_detects_macro_vintage_revisions(db):
    repo = MarketDataRepo(db)
    macro = instrument(id="macro_revision", market_type="macro", symbol="CPI",
                       name="CPI", instrument_type="macro", price_type="macro_value",
                       source_id="fred", source_symbol="CPIAUCSL")
    repo.sync_registry(InstrumentRegistry([macro]))
    repo.save_macro_observation("macro_revision", "fred", "economic",
        {"observation_date": "2025-01-01", "value": 310.2,
         "realtime_start": "2025-02-01", "realtime_end": "9999-12-31",
         "received_at": "2025-02-01T15:00:00+03:00",
         "is_realtime": False, "is_derived": True,
         "conflicting_sources": ["fred-vintage-check"]})
    first = db.execute("SELECT * FROM macro_data").fetchone()
    assert first["realtime_start"] == "2025-02-01" and first["is_revised"] == 0
    assert first["received_at"] == "2025-02-01T12:00:00.000Z"
    assert first["is_realtime"] == 0 and first["is_derived"] == 1
    assert first["conflicting_sources"] == '["fred-vintage-check"]'
    latest = {"observation_date": "2025-01-01", "value": 311.1,
              "realtime_start": "2025-03-01", "realtime_end": "2025-03-31"}
    repo.save_macro_observation("macro_revision", "fred", "economic", latest)
    repo.save_macro_observation("macro_revision", "fred", "economic", latest)
    unchanged_vintage = {"observation_date": "2025-01-01", "value": 311.1,
                         "realtime_start": "2025-04-01", "realtime_end": "9999-12-31"}
    repo.save_macro_observation("macro_revision", "fred", "economic", unchanged_vintage)
    rows = db.execute("SELECT value,is_revised FROM macro_data ORDER BY realtime_start").fetchall()
    assert [row["is_revised"] for row in rows] == [0, 1, 0]
    intervals = db.execute(
        "SELECT realtime_start,realtime_end FROM macro_data ORDER BY realtime_start"
    ).fetchall()
    assert [(row["realtime_start"], row["realtime_end"]) for row in intervals] == [
        ("2025-02-01", "2025-02-28"),
        ("2025-03-01", "2025-03-31"),
        ("2025-04-01", "9999-12-31"),
    ]
    assert repo.latest_macro_vintage("macro_revision", "fred") == "2025-04-01"


def test_repo_macro_vintage_update_rolls_back_if_insert_fails(db):
    repo = MarketDataRepo(db)
    macro = instrument(id="macro_atomic", market_type="macro", symbol="GDP",
                       name="GDP", instrument_type="macro", price_type="macro_value",
                       source_id="fred", source_symbol="GDP")
    repo.sync_registry(InstrumentRegistry([macro]))
    repo.save_macro_observation("macro_atomic", "fred", "economic",
        {"observation_date": "2025-01-01", "value": 1.0,
         "realtime_start": "2025-02-01", "realtime_end": "9999-12-31"})
    db.execute("""CREATE TRIGGER reject_macro_vintage BEFORE INSERT ON macro_data
                 WHEN NEW.realtime_start='2025-03-01'
                 BEGIN SELECT RAISE(ABORT, 'forced_insert_failure'); END""")

    with pytest.raises(sqlite3.IntegrityError, match="forced_insert_failure"):
        repo.save_macro_observation("macro_atomic", "fred", "economic",
            {"observation_date": "2025-01-01", "value": 1.1,
             "realtime_start": "2025-03-01", "realtime_end": "9999-12-31"})

    rows = db.execute(
        "SELECT realtime_start,realtime_end FROM macro_data ORDER BY realtime_start"
    ).fetchall()
    assert [(row["realtime_start"], row["realtime_end"]) for row in rows] == [
        ("2025-02-01", "9999-12-31")
    ]


def test_repo_macro_as_of_excludes_future_revisions(db):
    repo = MarketDataRepo(db)
    macro = instrument(id="macro_as_of", market_type="macro", symbol="CPI",
                       name="CPI", instrument_type="macro", price_type="macro_value",
                       source_id="fred", source_symbol="CPIAUCSL")
    repo.sync_registry(InstrumentRegistry([macro]))
    repo.save_macro_observation("macro_as_of", "fred", "economic",
        {"observation_date": "2025-01-01", "value": 310.2,
         "realtime_start": "2025-02-01", "realtime_end": "9999-12-31"})
    repo.save_macro_observation("macro_as_of", "fred", "economic",
        {"observation_date": "2025-01-01", "value": 311.1,
         "realtime_start": "2025-03-01", "realtime_end": "9999-12-31"})

    assert repo.macro_observations_as_of("macro_as_of", "fred", "2025-01-31") == []
    assert repo.macro_observations_as_of("macro_as_of", "fred", "2025-02-15")[0]["value"] == 310.2
    assert repo.macro_observations_as_of("macro_as_of", "fred", "2025-03-15")[0]["value"] == 311.1
    with pytest.raises(ValueError, match="macro_as_of_date_invalid"):
        repo.macro_observations_as_of("macro_as_of", "fred", "not-a-date")


def test_repo_eia_macro_without_vintage_is_idempotent_and_logs_status(db):
    repo = MarketDataRepo(db)
    item = instrument(id="eia_inventory", market_type="macro", symbol="WCESTUS1",
                      name="Crude inventory", instrument_type="inventory",
                      price_type="macro_value", source_id="eia",
                      source_symbol="PET.WCESTUS1.W")
    repo.sync_registry(InstrumentRegistry([item]))
    obs = {"observation_date": "2025-01-01", "value": 420000}
    repo.save_macro_observation("eia_inventory", "eia", "inventory", obs)
    repo.save_macro_observation("eia_inventory", "eia", "inventory", obs)
    assert db.execute("SELECT COUNT(*) FROM macro_data").fetchone()[0] == 1
    assert db.execute("SELECT is_revised FROM macro_data").fetchone()[0] is None
    repo.set_source_status("fred", "ok")
    repo.log_ingestion(source_id="fred", operation="collect", status="success",
                       started_at="2026-01-01T00:00:00Z", records_received=1, records_written=1)
    assert db.execute("SELECT status FROM market_source_status").fetchone()[0] == "ok"
    assert db.execute("SELECT COUNT(*) FROM market_ingestion_log").fetchone()[0] == 1

# Health — 4 cases
def test_health_aggregates_quotes_and_ohlcv_together(db):
    repo = MarketDataRepo(db)
    repo.sync_registry(InstrumentRegistry([instrument()]))
    repo.save_quote("sample", {"source_id": "yahoo_finance", "source_ts": "2026-01-01T00:00:00Z",
                               "received_at": "2026-01-01T00:00:05Z", "price": 10,
                               "fetch_latency_ms": 20})
    repo.save_ohlcv("sample", "yahoo_finance", "1d",
                    {"source_ts": "2026-01-01T00:00:01Z", "open": 10, "high": 12,
                     "low": 9, "close": 11, "volume": 1},
                    received_at="2026-01-01T00:00:06Z", fetch_latency_ms=40)
    result = MarketHealth(db).update_metrics("yahoo_finance", "sample")
    assert result["sample_count"] == 2
    assert result["avg_fetch_latency_ms"] == 30


def test_health_ignores_null_values_in_each_average(db):
    repo = MarketDataRepo(db)
    repo.sync_registry(InstrumentRegistry([instrument()]))
    repo.save_quote("sample", {"source_id": "yahoo_finance", "source_ts": "2026-01-01T00:00:00Z",
                               "received_at": "2026-01-01T00:00:05Z", "price": 10})
    result = MarketHealth(db).update_metrics("yahoo_finance", "sample")
    assert result["avg_fetch_latency_ms"] is None and result["sample_count"] == 1


def test_health_persists_independent_source_instrument_keys(db):
    repo = MarketDataRepo(db)
    repo.sync_registry(InstrumentRegistry([instrument(), instrument(id="other", symbol="XAGUSD", source_symbol="XAGUSD=X")]))
    health = MarketHealth(db)
    health.update_metrics("yahoo_finance", "sample")
    health.update_metrics("yahoo_finance", "other")
    assert db.execute("SELECT COUNT(*) FROM market_instrument_source_metrics").fetchone()[0] == 2


def test_health_rejects_invalid_sample_limit(db):
    with pytest.raises(ValueError, match="sample_limit_out_of_range"):
        MarketHealth(db, sample_limit=0)


# Engine and scheduler — 4 cases
class FakeYahoo:
    def fetch_chart(self, symbol, **kwargs):
        return {"source_id": "yahoo_finance", "symbol": symbol, "price": 10.0,
                "source_ts": "2026-01-01T00:00:00Z", "received_at": "2026-01-01T00:00:01Z",
                "fetch_latency_ms": 2, "is_realtime": False, "candles": []}
    def close(self):
        pass


class EmptySource:
    def close(self):
        pass


def test_engine_collects_delayed_gold_spot_with_provenance(db):
    class FakeGoldPrice:
        def fetch_spot(self, symbol):
            assert symbol == "XAU-USD-SPOT"
            return {
                "source_id": "goldprice_dev", "price": 2500.0,
                "source_ts": "2026-01-01T00:00:00Z",
                "received_at": "2026-01-01T00:00:01Z",
                "fetch_latency_ms": 2.0, "is_realtime": False,
                "delayed_minutes": 15,
            }
        def close(self):
            pass

    gold = instrument(
        id="gold_delayed", symbol="XAUUSD", name="Gold spot",
        source_id="goldprice_dev", source_symbol="XAU-USD-SPOT",
        expected_delay_seconds=900, coverage_status="PARTIAL",
    )
    engine = MarketEngine(
        db, registry=InstrumentRegistry([gold]), yahoo=EmptySource(),
        fred=EmptySource(), eia=EmptySource(), goldprice=FakeGoldPrice(),
    )
    result = engine.run_once()
    quote = db.execute("SELECT * FROM external_quotes").fetchone()
    instrument_row = db.execute(
        "SELECT coverage_status,expected_delay_seconds FROM external_instruments WHERE id='gold_delayed'"
    ).fetchone()
    status = db.execute(
        "SELECT status FROM market_source_status WHERE source_id='goldprice_dev'"
    ).fetchone()
    assert result["quotes_written"] == 1 and result["failures"] == 0
    assert quote["source_id"] == "goldprice_dev" and quote["is_realtime"] == 0
    assert quote["price"] == 2500.0
    assert instrument_row["coverage_status"] == "PARTIAL"
    assert instrument_row["expected_delay_seconds"] == 900
    assert status["status"] == "ok"


def test_engine_does_not_repersist_goldprice_cache_hit(db):
    class CachedGoldPrice:
        def fetch_spot(self, symbol):
            return {"cache_hit": True}
        def close(self):
            pass

    gold = instrument(
        id="gold_cached", symbol="XAUUSD", name="Gold spot",
        source_id="goldprice_dev", source_symbol="XAU-USD-SPOT",
        expected_delay_seconds=900, coverage_status="PARTIAL",
    )
    engine = MarketEngine(
        db, registry=InstrumentRegistry([gold]), yahoo=EmptySource(),
        fred=EmptySource(), eia=EmptySource(), goldprice=CachedGoldPrice(),
    )
    result = engine.run_once()
    log = db.execute("SELECT status,error_code FROM market_ingestion_log").fetchone()
    assert result["skipped"] == 1 and result["quotes_written"] == 0
    assert db.execute("SELECT COUNT(*) FROM external_quotes").fetchone()[0] == 0
    assert log["status"] == "skipped" and log["error_code"] == "provider_cache_hit"


def test_engine_persists_access_denied_and_blocks_retries_for_source(db):
    class ForbiddenYahoo:
        def __init__(self):
            self.calls = []

        def fetch_chart(self, symbol, **kwargs):
            self.calls.append(symbol)
            raise YahooUnavailable("yahoo_request_failed:http_status_403")

        def close(self):
            pass

    registry = InstrumentRegistry([
        instrument(),
        instrument(id="sample_other", symbol="XAGUSD", source_symbol="XAGUSD=X"),
    ])
    source = ForbiddenYahoo()
    engine = MarketEngine(
        db, registry=registry, yahoo=source,
        fred=EmptySource(), eia=EmptySource(),
    )

    result = engine.run_once()

    # The second instrument shares the source and must be skipped after HTTP 403.
    assert source.calls == ["XAUUSD=X"]
    assert result["failures"] == 1
    assert result["skipped"] == 1
    assert result["sources"] == {"yahoo_finance": "access_denied"}
    status = db.execute(
        "SELECT status,last_error FROM market_source_status WHERE source_id='yahoo_finance'"
    ).fetchone()
    assert status["status"] == "access_denied"
    assert "http_status_403" in status["last_error"]
    logs = db.execute(
        "SELECT status,error_code FROM market_ingestion_log ORDER BY rowid"
    ).fetchall()
    assert [(row["status"], row["error_code"]) for row in logs] == [
        ("failed", "access_denied"),
        ("skipped", "access_denied"),
    ]

def test_gold_api_display_source_is_excluded_from_market_engine_persistence(db):
    # GoldApiSource is intentionally not a MarketEngine adapter. Its dedicated
    # API route serves display quotes; the collection engine must not persist them.
    gold = instrument(
        id="gold_api_display_only", symbol="XAUUSD", name="Gold API display quote",
        source_id="gold_api", source_symbol="XAU", coverage_status="PARTIAL",
    )
    engine = MarketEngine(
        db, registry=InstrumentRegistry([gold]), yahoo=EmptySource(),
        fred=EmptySource(), eia=EmptySource(), goldprice=EmptySource(),
    )
    result = engine.run_once()

    assert result["quotes_written"] == 0
    assert result["ohlcv_written"] == 0
    assert result["failures"] == 1
    assert db.execute("SELECT COUNT(*) FROM external_quotes").fetchone()[0] == 0
    assert db.execute("SELECT COUNT(*) FROM external_ohlcv").fetchone()[0] == 0
    log = db.execute(
        "SELECT status,error_message FROM market_ingestion_log WHERE source_id='gold_api'"
    ).fetchone()
    assert log["status"] == "failed"
    assert "adapter_required:gold_api" in log["error_message"]


def test_engine_batch_collection_writes_quote(db):
    engine = MarketEngine(db, registry=InstrumentRegistry([instrument()]),
                          yahoo=FakeYahoo(), fred=EmptySource(), eia=EmptySource())
    result = engine.run_once()
    assert result["quotes_written"] == 1 and result["failures"] == 0


def test_engine_persists_eia_spot_prices_as_other_category(db):
    class FakeEia:
        def fetch_series(self, series_id):
            assert series_id == "PET.RWTC.D"
            return {
                "observations": [{
                    "observation_date": "2026-12-24", "value": 70.25,
                    "unit": "dollars per barrel",
                    "received_at": "2026-12-25T00:00:00Z",
                }],
                "fetch_latency_ms": 3.0,
            }
        def close(self):
            pass

    wti = instrument(
        id="eia_wti_spot", market_type="energy", symbol="WTI_SPOT",
        name="WTI Cushing daily spot price", instrument_type="spot",
        price_type="price", source_id="eia", source_symbol="PET.RWTC.D",
        unit="USD/barrel", expected_delay_seconds=86400, coverage_status="PARTIAL",
    )
    engine = MarketEngine(
        db, registry=InstrumentRegistry([wti]), yahoo=EmptySource(),
        fred=EmptySource(), eia=FakeEia(), goldprice=EmptySource(),
    )
    result = engine.run_once()
    row = db.execute("SELECT data_category,value FROM macro_data").fetchone()
    assert result["macro_written"] == 1 and result["failures"] == 0
    assert row["data_category"] == "other"
    assert row["value"] == 70.25


@pytest.mark.parametrize("source_id", ["fred", "eia"])
def test_engine_persists_macro_age_and_fetch_latency_metrics(db, source_id):
    instrument_type = "macro" if source_id == "fred" else "inventory"
    source_symbol = "GDP" if source_id == "fred" else "PET.WCESTUS1.W"
    macro = instrument(id="macro_metrics", market_type="macro", symbol="GDP",
                       name="GDP", instrument_type=instrument_type, price_type="macro_value",
                       source_id=source_id, source_symbol=source_symbol)

    class FakeMacroSource:
        def response(self):
            observation = {
                "observation_date": "2026-01-01", "value": 1.0,
                "received_at": "2026-01-01T00:00:10Z",
            }
            if source_id == "fred":
                observation.update({"realtime_start": "2026-01-02",
                                    "realtime_end": "9999-12-31"})
            return {"fetch_latency_ms": 42.5, "observations": [observation]}
        def fetch_observations(self, *args, **kwargs):
            return self.response()
        def fetch_series(self, *args, **kwargs):
            return self.response()
        def close(self):
            pass

    engine = MarketEngine(db, registry=InstrumentRegistry([macro]),
                          yahoo=EmptySource(),
                          fred=FakeMacroSource() if source_id == "fred" else EmptySource(),
                          eia=FakeMacroSource() if source_id == "eia" else EmptySource())
    result = engine.run_once()
    metrics = db.execute(
        "SELECT * FROM market_instrument_source_metrics WHERE source_id=? AND instrument_id='macro_metrics'",
        (source_id,),
    ).fetchone()
    log = db.execute(
        "SELECT details_json FROM market_ingestion_log WHERE source_id=?", (source_id,)
    ).fetchone()
    assert result["macro_written"] == 1 and result["failures"] == 0
    assert metrics["avg_data_age_seconds"] == 10
    assert metrics["avg_fetch_latency_ms"] == 42.5
    assert metrics["sample_count"] == 1
    assert '"fetch_latency_ms": 42.5' in log["details_json"]
    assert [(row["source_id"], row["instrument_id"])
            for row in engine.health.update_all()] == [(source_id, "macro_metrics")]


def test_engine_skips_adapter_required_instrument_without_fetching(db):
    class UnexpectedYahoo:
        def fetch_chart(self, *args, **kwargs):
            raise AssertionError("must_not_fetch_adapter_required_instrument")
        def close(self):
            pass

    gold_spot = instrument(
        id="gold_spot_required", source_id="unconfigured_provider",
        source_symbol="XAUUSD=X", coverage_status="ADAPTER_REQUIRED",
    )
    engine = MarketEngine(db, registry=InstrumentRegistry([gold_spot]),
                          yahoo=UnexpectedYahoo(), fred=EmptySource(), eia=EmptySource(),
                          goldprice=EmptySource())
    result = engine.run_once()
    row = db.execute(
        "SELECT status,error_code,error_message FROM market_ingestion_log"
    ).fetchone()
    assert result["skipped"] == 1 and result["failures"] == 0
    assert result["quotes_written"] == 0
    assert row["status"] == "skipped" and row["error_code"] == "needs_adapter"
    assert "XAUUSD=X" in row["error_message"]


def test_engine_classifies_http_403_as_access_denied_not_geo():
    assert MarketEngine._status_for_error(RuntimeError("http_status_403")) == "access_denied"
    assert MarketEngine._status_for_error(RuntimeError("forbidden_403")) == "access_denied"
    assert MarketEngine._status_for_error(RuntimeError("http_status_451")) == "geo_blocked"


def test_engine_persists_http_geo_block_in_source_status(db):
    assert MarketEngine._status_for_error(FredUnavailable("fred_api_key_missing")) == "credentials_missing"
    assert MarketEngine._status_for_error(RuntimeError("adapter_required:unknown")) == "needs_adapter"

    class BlockedYahoo:
        def fetch_chart(self, symbol, **kwargs):
            raise YahooUnavailable("yahoo_request_failed:http_status_451")
        def close(self):
            pass

    second = instrument(id="sample2", symbol="XAGUSD", name="Silver spot",
                        source_symbol="XAGUSD=X")
    engine = MarketEngine(db, registry=InstrumentRegistry([instrument(), second]),
                          yahoo=BlockedYahoo(), fred=EmptySource(), eia=EmptySource())
    result = engine.run_once()
    status = db.execute(
        "SELECT status,last_error FROM market_source_status WHERE source_id='yahoo_finance'"
    ).fetchone()
    assert result["failures"] == 1 and result["skipped"] == 1
    assert status["status"] == "geo_blocked"
    assert "451" in status["last_error"]
    ingestion = db.execute(
        "SELECT status FROM market_ingestion_log ORDER BY rowid"
    ).fetchall()
    assert [row["status"] for row in ingestion] == ["failed", "skipped"]

    missing_fred = instrument(
        id="missing_fred", market_type="macro", symbol="FEDFUNDS",
        name="Federal funds", instrument_type="macro", price_type="macro_value",
        source_id="fred", source_symbol="FEDFUNDS",
    )
    class MissingFred:
        def fetch_observations(self, *args, **kwargs):
            raise FredUnavailable("fred_api_key_missing")
        def close(self):
            pass
    fred_engine = MarketEngine(
        db, registry=InstrumentRegistry([missing_fred]), yahoo=EmptySource(),
        fred=MissingFred(), eia=EmptySource(),
    )
    fred_engine.run_once()
    fred_status = db.execute(
        "SELECT status FROM market_source_status WHERE source_id='fred'"
    ).fetchone()
    assert fred_status["status"] == "credentials_missing"


def test_scheduler_rejects_invalid_mode_and_short_interval():
    with pytest.raises(ValueError, match="invalid_market_run_mode"):
        MarketScheduler(None, mode="realtime")
    with pytest.raises(ValueError, match="interval_seconds"):
        MarketScheduler(None, interval_seconds=1)

def test_scheduler_stop_sets_stop_signal():
    scheduler = MarketScheduler(None)
    scheduler.stop()
    assert scheduler._stop.is_set()


# Acceptance — 5 cases
def test_unit06_migration_preserves_existing_and_additive_tables_after_b03(db):
    rows = db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()
    tables = {row["name"] for row in rows}
    expected_new_tables = {
        "external_markets", "external_instruments", "external_symbol_mappings",
        "external_ohlcv", "external_quotes", "macro_data", "market_source_status",
        "market_ingestion_log", "market_instrument_source_metrics",
    }
    expected_b01_tables = {
        "orderbook_observations", "orderbook_observation_levels", "orderbook_stream_state",
        "funding_observations", "open_interest_observations", "long_short_observations",
        "liquidation_events", "capability_evidence", "leverage_observations",
    }
    expected_b03_tables = {
        "news_sources", "news_intelligence_items", "news_item_revisions",
        "event_intelligence", "event_intelligence_revisions",
        "macro_release_events", "macro_release_revisions",
        "macro_series_registry", "macro_series_access_reviews", "event_news_links",
    }
    assert len(rows) == 78
    assert len(expected_b03_tables) == 10
    assert expected_b03_tables <= tables
    assert "alert_records" in tables
    assert len(expected_new_tables) == 9
    assert len(expected_b01_tables) == 9
    assert expected_new_tables <= tables
    assert expected_b01_tables <= tables
    macro_revision = {row["name"]: row for row in db.execute("PRAGMA table_info(macro_data)")}
    quote_revision = {row["name"]: row for row in db.execute("PRAGMA table_info(external_quotes)")}
    ohlcv_revision = {row["name"]: row for row in db.execute("PRAGMA table_info(external_ohlcv)")}
    assert macro_revision["is_revised"]["notnull"] == 0
    assert quote_revision["is_revised"]["notnull"] == 1
    assert ohlcv_revision["is_revised"]["notnull"] == 1


def test_unit06_foreign_keys_are_enforced(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("""INSERT INTO external_instruments
        (id,market_id,symbol,name,instrument_type,price_type,coverage_status,created_at,updated_at)
        VALUES('x','missing','X','X','spot','price','ADAPTER_REQUIRED','now','now')""")


def test_registry_distinguishes_futures_from_spot():
    registry = InstrumentRegistry()
    assert registry.get("wti_future").instrument_type == "future"
    assert registry.get("brent_future").instrument_type == "future"
    assert registry.get("gold_spot").instrument_type == "spot"


def test_registry_correctly_names_eurusd_pair():
    assert InstrumentRegistry().get("eurusd").symbol == "EURUSD"


def test_external_quotes_and_ohlcv_do_not_touch_legacy_crypto_tables(db):
    before = db.execute("SELECT COUNT(*) FROM tickers").fetchone()[0]
    repo = MarketDataRepo(db)
    repo.sync_registry(InstrumentRegistry([instrument()]))
    repo.save_quote("sample", {"source_id": "yahoo_finance", "source_ts": "2026-01-01T00:00:00Z",
                               "received_at": "2026-01-01T00:00:01Z", "price": 1})
    after = db.execute("SELECT COUNT(*) FROM tickers").fetchone()[0]
    assert before == after == 0


# MetalCharts free-tier adapter — deterministic contract checks
def metalcharts_client(payload=None, status=200, seen=None):
    def handler(request):
        if seen is not None:
            seen["url"] = str(request.url)
            seen["authorization"] = request.headers.get("Authorization")
        if request.url.path.endswith("/gold"):
            default = {
                "symbol": "XAU", "name": "Gold", "price": 4200.5,
                "currency": "USD", "unit": "toz",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "stale": False, "attribution": "Metal prices by MetalCharts",
            }
        else:
            default = {"success": True, "data": {"XAU": {
                "symbol": "XAU", "price": 4200.5, "currency": "USD", "unit": "toz",
                "timestamp": datetime.now(timezone.utc).isoformat(), "stale": False}},
                "currency": "USD", "isStale": False}
        return httpx.Response(status, json=payload if payload is not None else default)
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_metalcharts_keyless_gold_spot_and_attribution():
    seen = {}
    source = MetalChartsSource(api_key="", client=metalcharts_client(seen=seen))
    data = source.fetch_spot("XAU-USD-SPOT")
    assert data["source_id"] == "metalcharts" and data["price"] == 4200.5
    assert data["is_realtime"] is False
    assert data["attribution_url"] == "https://metalcharts.org"
    assert seen["url"].endswith("/v1/gold") and seen["authorization"] is None


def test_metalcharts_requires_free_key_for_non_gold_metals():
    source = MetalChartsSource(api_key="", client=metalcharts_client())
    with pytest.raises(MetalChartsUnavailable, match="api_key_missing"):
        source.fetch_spot("XAG-USD-SPOT")


def test_metalcharts_authenticated_spot_uses_allowlisted_symbol_and_units():
    seen = {}
    payload = {"success": True, "data": {"XAG": {
        "symbol": "XAG", "price": 51.25, "currency": "USD", "unit": "toz",
        "timestamp": datetime.now(timezone.utc).isoformat(), "stale": False}},
        "currency": "USD", "isStale": False}
    source = MetalChartsSource(api_key="free-test-key", client=metalcharts_client(payload, seen=seen))
    data = source.fetch_spot("XAG-USD-SPOT")
    assert data["price"] == 51.25 and seen["authorization"] == "Bearer free-test-key"
    assert seen["url"].endswith("/v1/prices")


def test_metalcharts_rejects_stale_and_wrong_units():
    stale = {"success": True, "data": {"XAU": {
        "symbol": "XAU", "price": 4200, "currency": "USD", "unit": "toz",
        "timestamp": datetime.now(timezone.utc).isoformat(), "stale": True}}}
    with pytest.raises(MetalChartsUnavailable, match="stale_data"):
        MetalChartsSource(api_key="k", client=metalcharts_client(stale)).fetch_spot("XAU-USD-SPOT")
    wrong = {"success": True, "data": {"XAU": {
        "symbol": "XAU", "price": 4200, "currency": "USD", "unit": "g",
        "timestamp": datetime.now(timezone.utc).isoformat(), "stale": False}}}
    with pytest.raises(MetalChartsUnavailable, match="quote_unit_mismatch"):
        MetalChartsSource(api_key="k", client=metalcharts_client(wrong)).fetch_spot("XAU-USD-SPOT")


def test_metalcharts_rejects_rate_limit_and_invalid_price():
    with pytest.raises(MetalChartsUnavailable, match="rate_limited"):
        MetalChartsSource(api_key="k", client=metalcharts_client(status=429)).fetch_spot("XAU-USD-SPOT")
    bad = {"success": True, "data": {"XAU": {
        "symbol": "XAU", "price": "NaN", "currency": "USD", "unit": "toz",
        "timestamp": datetime.now(timezone.utc).isoformat(), "stale": False}}}
    with pytest.raises(MetalChartsUnavailable, match="invalid_price"):
        MetalChartsSource(api_key="k", client=metalcharts_client(bad)).fetch_spot("XAU-USD-SPOT")
