from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from radar import api
from radar.markets.source_gold_api import GoldApiSource, SourceUnavailable


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


class FakeHttpClient:
    def __init__(self, payload):
        self.payload = payload

    def get(self, *args, **kwargs):
        return FakeResponse(self.payload)


def payload(symbol="XAU", price=4321.5, updated=None, currency="USD"):
    return {
        "symbol": symbol,
        "currency": currency,
        "price": price,
        "updatedAt": updated or datetime.now(timezone.utc).isoformat(),
    }


def test_gold_api_source_normalizes_valid_quote():
    source = GoldApiSource(client=FakeHttpClient(payload("XAG", 31.25)))
    result = source.fetch_spot("XAG")
    assert result["symbol"] == "XAG"
    assert result["price"] == 31.25
    assert result["source_id"] == "gold_api"
    assert result["unit"] == "USD per troy ounce"
    assert result["is_realtime"] is False
    assert result["source_ts"] == result["updatedAt"]
    assert datetime.fromisoformat(result["received_at"].replace("Z", "+00:00")).tzinfo is not None


@pytest.mark.parametrize("symbol", ["", "BTC", "xau-usd"])
def test_gold_api_rejects_unsupported_symbols(symbol):
    source = GoldApiSource(client=FakeHttpClient(payload()))
    with pytest.raises(SourceUnavailable, match="symbol_unsupported"):
        source.fetch_spot(symbol)


def test_gold_api_rejects_wrong_identity_or_currency():
    source = GoldApiSource(client=FakeHttpClient(payload("XAG", currency="EUR")))
    with pytest.raises(SourceUnavailable, match="identity_or_currency"):
        source.fetch_spot("XAU")


def test_gold_api_rejects_stale_quote():
    old = (datetime.now(timezone.utc) - timedelta(seconds=120)).isoformat()
    source = GoldApiSource(client=FakeHttpClient(payload(updated=old)))
    with pytest.raises(SourceUnavailable, match="stale_quote"):
        source.fetch_spot("XAU")


@pytest.mark.parametrize("bad_price", [-1, "NaN", "Infinity", "1e10000"])
def test_gold_api_rejects_invalid_price(bad_price):
    source = GoldApiSource(client=FakeHttpClient(payload(price=bad_price)))
    with pytest.raises(SourceUnavailable, match="price_invalid"):
        source.fetch_spot("XAU")


def test_gold_api_rejects_future_timestamp():
    future = (datetime.now(timezone.utc) + timedelta(minutes=3)).isoformat()
    source = GoldApiSource(client=FakeHttpClient(payload(updated=future)))
    with pytest.raises(SourceUnavailable, match="future_timestamp"):
        source.fetch_spot("XAU")


def test_gold_api_rejects_timestamp_without_timezone():
    source = GoldApiSource(client=FakeHttpClient(payload(updated="2026-12-26T05:00:00")))
    with pytest.raises(SourceUnavailable, match="timezone_missing"):
        source.fetch_spot("XAU")


def test_endpoint_returns_validated_quote(monkeypatch):
    class FakeSource:
        UNITS = {"XAU": "USD per troy ounce"}
        MAX_AGE_SECONDS = 90

        def fetch_spot(self, symbol):
            return {"symbol": symbol.upper(), "price": 10.0, "source_id": "gold_api"}

        def close(self):
            pass

    monkeypatch.setattr(api, "GoldApiSource", FakeSource)
    response = TestClient(api.app).get("/api/v1/markets/metals/spot/XAU")
    assert response.status_code == 200
    assert response.json()["source_id"] == "gold_api"
    assert response.json()["cache_hit"] is False


def test_endpoint_caches_only_within_provider_refresh_and_quote_freshness(monkeypatch):
    calls = []

    class FakeSource:
        UNITS = {"XAU": "USD per troy ounce"}
        MAX_AGE_SECONDS = 90

        def fetch_spot(self, symbol):
            calls.append(symbol)
            return {
                "symbol": symbol,
                "price": 4321.5,
                "source_id": "gold_api",
                "updatedAt": datetime.now(timezone.utc).isoformat(),
                "refresh_interval_seconds": 30,
            }

        def close(self):
            pass

    api._GOLD_QUOTE_CACHE.clear()
    monkeypatch.setattr(api, "GoldApiSource", FakeSource)
    client = TestClient(api.app)
    first = client.get("/api/v1/markets/metals/spot/XAU")
    second = client.get("/api/v1/markets/metals/spot/XAU")

    assert first.status_code == second.status_code == 200
    assert first.json()["cache_hit"] is False
    assert second.json()["cache_hit"] is True
    assert 0 <= second.json()["cache_age_seconds"] < 30
    assert calls == ["XAU"]
    api._GOLD_QUOTE_CACHE.clear()


def test_endpoint_cache_isolated_by_symbol(monkeypatch):
    calls = []

    class FakeSource:
        UNITS = {"XAU": "USD per troy ounce", "XAG": "USD per troy ounce"}
        MAX_AGE_SECONDS = 90

        def fetch_spot(self, symbol):
            calls.append(symbol)
            return {
                "symbol": symbol,
                "price": 10.0,
                "source_id": "gold_api",
                "updatedAt": datetime.now(timezone.utc).isoformat(),
                "refresh_interval_seconds": 30,
            }

        def close(self):
            pass

    api._GOLD_QUOTE_CACHE.clear()
    monkeypatch.setattr(api, "GoldApiSource", FakeSource)
    client = TestClient(api.app)
    gold = client.get("/api/v1/markets/metals/spot/XAU")
    silver = client.get("/api/v1/markets/metals/spot/XAG")

    assert gold.status_code == silver.status_code == 200
    assert calls == ["XAU", "XAG"]
    api._GOLD_QUOTE_CACHE.clear()


def test_endpoint_hides_unavailable_quote(monkeypatch):
    class FakeSource:
        UNITS = {"XAU": "USD per troy ounce"}

        def fetch_spot(self, symbol):
            raise SourceUnavailable("provider failure details")

        def close(self):
            pass

    monkeypatch.setattr(api, "GoldApiSource", FakeSource)
    response = TestClient(api.app).get("/api/v1/markets/metals/spot/XAU")
    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "metal_quote_unavailable"
    assert "provider failure details" not in response.text


def test_root_serves_the_pwa_from_the_same_origin():
    response = TestClient(api.app).get("/")
    assert response.status_code == 200
    assert '<html lang="ar" dir="rtl">' in response.text
    assert 'js/main.js' in response.text
