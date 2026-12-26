from datetime import datetime, timedelta, timezone

import httpx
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


def test_gold_api_rejects_invalid_price():
    source = GoldApiSource(client=FakeHttpClient(payload(price=-1)))
    with pytest.raises(SourceUnavailable, match="price_invalid"):
        source.fetch_spot("XAU")


def test_endpoint_returns_validated_quote(monkeypatch):
    class FakeSource:
        def fetch_spot(self, symbol):
            return {"symbol": symbol.upper(), "price": 10.0, "source_id": "gold_api"}

        def close(self):
            pass

    monkeypatch.setattr(api, "GoldApiSource", FakeSource)
    response = TestClient(api.app).get("/api/v1/markets/metals/spot/XAU")
    assert response.status_code == 200
    assert response.json()["source_id"] == "gold_api"


def test_endpoint_hides_unavailable_quote(monkeypatch):
    class FakeSource:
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
