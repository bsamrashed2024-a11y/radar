from decimal import Decimal
import asyncio

import httpx
import pytest

from radar.b01.binance_usdm_derivatives import (
    BinanceDerivativesHttpError,
    BinanceDerivativesProtocolError,
    BinanceUSDMDerivativesAdapter,
    classify_http_error,
    funding_interval_seconds,
    parse_funding_record,
    parse_global_long_short,
    parse_liquidation_event,
    parse_open_interest,
    parse_open_interest_history,
    period_seconds,
    normalize_symbol,
)


def test_funding_interval_is_not_assumed_when_funding_info_has_no_symbol():
    assert funding_interval_seconds([], "BTCUSDT") is None
    rows = [{"symbol": "BTCUSDT", "fundingIntervalHours": 4}]
    assert funding_interval_seconds(rows, "BTC/USDT") == 14_400


def test_funding_record_preserves_raw_settled_rate_and_interval_semantics():
    record = parse_funding_record({
        "symbol": "BTCUSDT",
        "fundingRate": "-0.00025000",
        "fundingTime": 1_700_000_000_000,
        "markPrice": "65000.125",
        "rateType": "Regular",
    }, interval_seconds=14_400)
    assert record.observation.rate == Decimal("-0.00025000")
    assert record.observation.interval_seconds == 14_400
    assert record.observation.convention == "SIMPLE_PER_INTERVAL"
    assert record.mark_price == Decimal("65000.125")
    assert record.rate_type == "Regular"
    assert record.rate_kind == "SETTLED"
    assert record.source_ts.endswith("Z")


def test_funding_record_without_interval_cannot_be_annualized():
    record = parse_funding_record({
        "symbol": "BTCUSDT", "fundingRate": "0.0001",
        "fundingTime": 1_700_000_000_000,
    })
    assert record.observation.interval_seconds is None
    with pytest.raises(ValueError, match="funding_annualization_semantics_required"):
        record.observation.annualized_simple_rate()


def test_open_interest_preserves_unspecified_native_units_and_explicit_value_currency():
    current = parse_open_interest({
        "symbol": "BTCUSDT", "openInterest": "10659.509", "time": 1_700_000_000_000,
    })
    assert current.observation.raw_unit == "OTHER"
    assert current.observation.raw_value == Decimal("10659.509")

    historical = parse_open_interest_history({
        "symbol": "BTCUSDT", "sumOpenInterest": "20403.123",
        "sumOpenInterestValue": "176196512.12", "timestamp": 1_700_000_000_000,
    })
    assert historical.observation.raw_unit == "OTHER"
    assert historical.provider_notional_raw == Decimal("176196512.12")
    assert historical.notional_currency is None
    assert historical.observation.provider_notional == Decimal("176196512.12")
    assert historical.observation.notional_currency is None

    explicitly_typed = parse_open_interest_history({
        "symbol": "BTCUSDT", "sumOpenInterest": "20403.123",
        "sumOpenInterestValue": "176196512.12", "timestamp": 1_700_000_000_000,
    }, notional_currency="USDT")
    assert explicitly_typed.notional_currency == "USDT"
    assert explicitly_typed.observation.provider_notional == Decimal("176196512.12")
    assert explicitly_typed.observation.notional_currency == "USDT"


def test_global_long_short_accounts_are_population_labeled_and_time_windowed():
    record = parse_global_long_short({
        "symbol": "BTCUSDT", "longShortRatio": "1.8105",
        "longAccount": "0.6442", "shortAccount": "0.3558",
        "timestamp": 1_700_000_000_000,
    }, period="5m")
    assert record.long_pct == Decimal("64.4200")
    assert record.short_pct == Decimal("35.5800")
    assert record.provider_ratio == Decimal("1.8105")
    assert record.population_definition == "ALL_TRADER_ACCOUNTS"
    assert record.time_window_seconds == 300


def test_global_long_short_rejects_fraction_out_of_range_and_unknown_period():
    with pytest.raises(BinanceDerivativesProtocolError, match="long_short_fraction_out_of_range"):
        parse_global_long_short({
            "symbol": "BTCUSDT", "longShortRatio": "1",
            "longAccount": "1.1", "shortAccount": "0.2", "timestamp": 1,
        }, period="5m")
    with pytest.raises(ValueError, match="unsupported_binance_period"):
        period_seconds("10m")


def test_liquidation_stream_is_explicitly_sampled_partial_and_market_scoped():
    record = parse_liquidation_event({
        "e": "forceOrder", "E": 1_700_000_000_000,
        "o": {
            "s": "BTCUSDT", "S": "SELL", "o": "LIMIT", "f": "IOC",
            "q": "0.014", "p": "9910", "ap": "9910", "X": "FILLED",
            "l": "0.014", "z": "0.014", "T": 1_700_000_000_000,
        },
        "st": 1,
    }, market_id="binance-btcusdt-swap", amount_unit="BASE_ASSET")
    assert record.side == "LONG"
    assert record.side_mapping_method == "opposite_order_side_v1"
    assert record.order_side == "SELL"
    assert record.amount == Decimal("0.014")
    assert record.amount_unit == "BASE_ASSET"
    assert record.provider_event_id is None
    assert record.dedupe_method_version == "composite-sha256-v1"
    assert record.data_state == "PARTIAL"
    assert record.completeness == "SAMPLED_LARGEST_PER_SYMBOL_PER_1000MS"


def test_liquidation_stream_rejects_coin_m_and_ambiguous_amount_units():
    payload = {
        "e": "forceOrder", "E": 1_700_000_000_000,
        "o": {"s": "BTCUSDT", "S": "BUY", "l": "1", "ap": "65000", "T": 1_700_000_000_000},
        "st": 2,
    }
    with pytest.raises(BinanceDerivativesProtocolError, match="not_usdm_liquidation_event"):
        parse_liquidation_event(payload, market_id="m", amount_unit="CONTRACTS")
    payload["st"] = 1
    with pytest.raises(BinanceDerivativesProtocolError, match="liquidation_amount_unit_required"):
        parse_liquidation_event(payload, market_id="m", amount_unit="UNKNOWN")


@pytest.mark.parametrize("status,state", [
    (418, "RATE_LIMITED"), (429, "RATE_LIMITED"),
    (403, "ACCESS_DENIED"), (451, "GEO_BLOCKED"), (503, "DEGRADED"),
])
def test_http_error_classification(status, state):
    assert classify_http_error(status) == state


@pytest.mark.asyncio
async def test_public_funding_transport_uses_documented_endpoints_and_no_credentials():
    seen = []

    async def handler(request):
        seen.append(request)
        if request.url.path.endswith("/fundingInfo"):
            return httpx.Response(200, json=[{"symbol": "BTCUSDT", "fundingIntervalHours": 4}])
        if request.url.path.endswith("/fundingRate"):
            return httpx.Response(200, json=[{
                "symbol": "BTCUSDT", "fundingRate": "0.0001",
                "fundingTime": 1_700_000_000_000, "markPrice": "65000",
                "rateType": "Regular",
            }])
        return httpx.Response(404)

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    try:
        rows = await BinanceUSDMDerivativesAdapter().fetch_funding_history(
            "BTC/USDT", limit=5, client=client
        )
    finally:
        await client.aclose()

    assert len(rows) == 1
    assert rows[0].observation.interval_seconds == 14_400
    assert [request.url.path for request in seen] == [
        "/fapi/v1/fundingInfo", "/fapi/v1/fundingRate"
    ]
    assert seen[1].url.params["symbol"] == "BTCUSDT"
    assert seen[1].url.params["limit"] == "5"
    assert all("X-MBX-APIKEY" not in request.headers for request in seen)


@pytest.mark.asyncio
async def test_public_open_interest_and_long_short_transport():
    seen = []

    async def handler(request):
        seen.append(request)
        if request.url.path.endswith("/openInterest"):
            return httpx.Response(200, json={
                "symbol": "BTCUSDT", "openInterest": "100", "time": 1_700_000_000_000
            })
        if request.url.path.endswith("/openInterestHist"):
            return httpx.Response(200, json=[{
                "symbol": "BTCUSDT", "sumOpenInterest": "100",
                "sumOpenInterestValue": "6500000", "timestamp": 1_700_000_000_000
            }])
        if request.url.path.endswith("/globalLongShortAccountRatio"):
            return httpx.Response(200, json=[{
                "symbol": "BTCUSDT", "longShortRatio": "1.5",
                "longAccount": "0.6", "shortAccount": "0.4",
                "timestamp": 1_700_000_000_000
            }])
        return httpx.Response(404)

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    adapter = BinanceUSDMDerivativesAdapter()
    try:
        current = await adapter.fetch_open_interest("BTCUSDT", client=client)
        history = await adapter.fetch_open_interest_history("BTCUSDT", period="1h", client=client)
        ratios = await adapter.fetch_global_long_short("BTCUSDT", period="1h", client=client)
    finally:
        await client.aclose()

    assert current.observation.raw_value == Decimal("100")
    assert history[0].provider_notional_raw == Decimal("6500000")
    assert ratios[0].time_window_seconds == 3600
    assert [r.url.path for r in seen] == [
        "/fapi/v1/openInterest", "/futures/data/openInterestHist",
        "/futures/data/globalLongShortAccountRatio",
    ]


@pytest.mark.asyncio
async def test_public_derivatives_transport_preserves_retry_after_and_rate_limit_state():
    async def handler(request):
        return httpx.Response(429, headers={"Retry-After": "7"}, json={"code": -1003})
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    try:
        with pytest.raises(BinanceDerivativesHttpError) as error:
            await BinanceUSDMDerivativesAdapter().fetch_open_interest("BTCUSDT", client=client)
    finally:
        await client.aclose()
    assert error.value.state == "RATE_LIMITED"
    assert error.value.retry_after == "7"


def test_symbol_normalization_handles_ccxt_settlement_suffix_and_rejects_unicode():
    assert normalize_symbol("BTC/USDT:USDT") == "BTCUSDT"
    with pytest.raises(ValueError, match="invalid_binance_symbol"):
        normalize_symbol("ＢＴＣＵＳＤＴ")


def test_liquidation_symbol_type_rejects_boolean_one():
    payload = {
        "e": "forceOrder", "E": 1_700_000_000_000,
        "o": {"s": "BTCUSDT", "S": "SELL", "l": "1", "ap": "65000", "T": 1_700_000_000_000},
        "st": True,
    }
    with pytest.raises(BinanceDerivativesProtocolError, match="not_usdm_liquidation_event"):
        parse_liquidation_event(payload, market_id="m", amount_unit="BASE_ASSET")


@pytest.mark.asyncio
async def test_liquidation_stream_stop_signal_interrupts_blocked_receive():
    class FakeWebSocket:
        async def recv(self):
            await asyncio.sleep(30)

    class FakeConnection:
        async def __aenter__(self):
            return FakeWebSocket()
        async def __aexit__(self, exc_type, exc, tb):
            return False

    def fake_connect(*args, **kwargs):
        return FakeConnection()

    stop = asyncio.Event()
    stream = BinanceUSDMDerivativesAdapter().liquidation_events(
        stop, amount_unit="BASE_ASSET", market_id_by_symbol={"BTC/USDT:USDT": "m"},
        connect=fake_connect,
    )
    pending = asyncio.create_task(stream.__anext__())
    await asyncio.sleep(0)
    stop.set()
    with pytest.raises(StopAsyncIteration):
        await asyncio.wait_for(pending, timeout=1)


def test_open_interest_native_units_remain_unspecified_without_contract_metadata():
    current = parse_open_interest({
        "symbol": "BTCUSDT", "openInterest": "123.456", "time": 1_700_000_000_000,
    })
    historical = parse_open_interest_history({
        "symbol": "BTCUSDT", "sumOpenInterest": "123.456",
        "sumOpenInterestValue": "987654.321", "timestamp": 1_700_000_000_000,
    })
    assert current.observation.raw_unit == "OTHER"
    assert historical.observation.raw_unit == "OTHER"
    assert historical.notional_currency is None
    assert historical.provider_notional_raw == Decimal("987654.321")
