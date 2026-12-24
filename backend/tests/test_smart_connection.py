"""Regression tests for bounded SmartConnection retries."""
import httpx
import pytest

from radar.connectors.smart_connection import SmartConnection


def response(status: int, headers=None):
    return httpx.Response(status, headers=headers or {}, request=httpx.Request("GET", "https://example.test"))


@pytest.mark.asyncio
async def test_retries_transient_server_error_then_succeeds():
    calls, sleeps = 0, []
    async def sleep(delay):
        sleeps.append(delay)
    async def request():
        nonlocal calls
        calls += 1
        return response(503 if calls == 1 else 200)
    smart = SmartConnection(max_retries=2, sleep=sleep, random_fn=lambda: 0.5)
    result = await smart.request(request)
    assert result.status_code == 200
    assert calls == 2
    assert len(sleeps) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("status", [403, 451])
async def test_never_retries_access_or_geo_restrictions(status):
    calls = 0
    async def sleep(_):
        pytest.fail("must not sleep for forbidden/geographic response")
    async def request():
        nonlocal calls
        calls += 1
        return response(status)
    result = await SmartConnection(sleep=sleep).request(request)
    assert result.status_code == status
    assert calls == 1


@pytest.mark.asyncio
async def test_429_respects_retry_after_header():
    sleeps, calls = [], 0
    async def sleep(delay):
        sleeps.append(delay)
    async def request():
        nonlocal calls
        calls += 1
        return response(429, {"Retry-After": "3"}) if calls == 1 else response(200)
    result = await SmartConnection(sleep=sleep).request(request)
    assert result.status_code == 200
    assert sleeps == [3.0]


@pytest.mark.asyncio
async def test_excessive_retry_after_returns_response_without_retry():
    calls = 0
    async def sleep(_):
        pytest.fail("excessive Retry-After must not be shortened")
    async def request():
        nonlocal calls
        calls += 1
        return response(429, {"Retry-After": "120"})
    result = await SmartConnection(retry_after_cap=30, sleep=sleep).request(request)
    assert result.status_code == 429
    assert calls == 1


@pytest.mark.asyncio
async def test_network_timeout_retries_are_bounded():
    calls, sleeps = 0, []
    async def sleep(delay):
        sleeps.append(delay)
    async def request():
        nonlocal calls
        calls += 1
        raise httpx.ReadTimeout("timed out")
    smart = SmartConnection(max_retries=2, sleep=sleep, random_fn=lambda: 0.5)
    with pytest.raises(httpx.ReadTimeout):
        await smart.request(request)
    assert calls == 3
    assert len(sleeps) == 2


@pytest.mark.asyncio
async def test_base_connector_exposes_smart_connection():
    from radar.connectors.binance_connector import BinanceConnector
    connector = BinanceConnector()
    assert connector.smart_connection.max_retries == 2

@pytest.mark.parametrize("exchange", [
    "binance", "bybit", "okx", "coinbase", "kraken",
    "kucoin", "gateio", "bitget", "mexc", "htx",
])
def test_all_exchange_rest_get_calls_use_smart_connection(exchange):
    from pathlib import Path
    connector_file = (
        Path(__file__).resolve().parents[1]
        / "radar" / "connectors" / f"{exchange}_connector.py"
    )
    source = connector_file.read_text(encoding="utf-8")
    assert "await client.get(" not in source
    assert source.count("await self.request_with_retry(client.get,") == 5
