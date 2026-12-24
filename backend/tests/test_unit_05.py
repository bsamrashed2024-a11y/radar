"""Mock-only unit tests for Unit 05; all synthetic payloads are TEST_FIXTUREs."""
import asyncio
import importlib
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest

from radar.connectors.base import BaseConnector
from radar.connectors.response_validation import valid_rest_probe
from radar.streams.buffer import BufferItem, MarketDataBuffer
from radar.streams.latency_tracker import LatencyTracker
from radar.streams.market_stream import (
    RAW_FIELDS_FOR_VERIFICATION, MarketStream, TickerNormalizer, extract_path,
)
from radar.streams.polling_scheduler import PollingScheduler
from radar.streams.rate_limiter import RateLimiter
from radar.streams.stale_data_detector import StaleDataDetector
from radar.streams.stream_engine import StreamEngine
from radar.streams.stream_health import HealthState, StreamHealth
from radar.streams.subscription_manager import SubscriptionManager


EXCHANGES = (
    "binance", "bybit", "okx", "coinbase", "kraken",
    "kucoin", "gateio", "bitget", "mexc", "htx",
)
MODULE_NAMES = {
    "binance": "binance_connector", "bybit": "bybit_connector",
    "okx": "okx_connector", "coinbase": "coinbase_connector",
    "kraken": "kraken_connector", "kucoin": "kucoin_connector",
    "gateio": "gateio_connector", "bitget": "bitget_connector",
    "mexc": "mexc_connector", "htx": "htx_connector",
}


def _connector_module_and_type(exchange_id):
    module = importlib.import_module(f"radar.connectors.{MODULE_NAMES[exchange_id]}")
    connector_type = next(
        value for value in vars(module).values()
        if isinstance(value, type) and getattr(value, "exchange_id", None) == exchange_id
    )
    return module, connector_type

NOW_MS = int(datetime.now(timezone.utc).timestamp() * 1000)
MOCK_TICKER_FIXTURES = {
    "binance": {
        "MOCK": True, "bidPrice": "99", "askPrice": "101", "lastPrice": "100",
        "volume": "2.5", "quoteVolume": "250", "closeTime": NOW_MS,
    },
    "bybit": {
        "MOCK": True, "time": NOW_MS,
        "result": {"list": [{"bid1Price": "99", "ask1Price": "101",
                             "lastPrice": "100", "volume24h": "2.5",
                             "turnover24h": "250", "price24hPcnt": "0.01"}]},
    },
    "okx": {
        "MOCK": True, "data": [{"bidPx": "99", "askPx": "101", "last": "100",
                                "vol24h": "2.5", "volCcy24h": "250",
                                "ts": str(NOW_MS)}],
    },
    "coinbase": {
        "MOCK": True, "bid": "99", "ask": "101", "price": "100",
        "volume": "2.5", "time": datetime.now(timezone.utc).isoformat(),
    },
    "kraken": {
        "MOCK": True, "result": {"XTESTZUSD": {
            "a": ["101", "1", "1"], "b": ["99", "1", "1"],
            "c": ["100", "1"], "v": ["1.0", "2.5"],
        }},
    },
    "kucoin": {
        "MOCK": True, "data": {"buy": "99", "sell": "101", "last": "100",
                               "vol": "2.5", "volValue": "250",
                               "changeRate": "0.01", "time": NOW_MS},
    },
    "gateio": [{
        "MOCK": True, "highest_bid": "99", "lowest_ask": "101", "last": "100",
        "base_volume": "2.5", "quote_volume": "250", "update": NOW_MS // 1000,
    }],
    "bitget": {
        "MOCK": True, "data": [{"bidPr": "99", "askPr": "101", "lastPr": "100",
                                "baseVolume": "2.5", "quoteVolume": "250",
                                "ts": str(NOW_MS)}],
    },
    "mexc": {
        "MOCK": True, "bidPrice": "99", "askPrice": "101", "lastPrice": "100",
        "volume": "2.5", "quoteVolume": "250", "closeTime": NOW_MS,
    },
    "htx": {
        "MOCK": True, "ts": NOW_MS,
        "tick": {"bid": ["99", "1"], "ask": ["101", "1"], "close": "100",
                 "amount": "2.5", "vol": "250", "id": NOW_MS // 1000},
    },
}

MOCK_REST_PROBE_FIXTURES = {
    "binance": {},
    "bybit": {"retCode": 0, "result": {"timeSecond": "1"}},
    "okx": {"code": "0", "data": [{"ts": "1"}]},
    "coinbase": {"iso": "2026-01-01T00:00:00Z", "epoch": 1},
    "kraken": {"error": [], "result": {"unixtime": 1, "rfc3339": "x"}},
    "kucoin": {"code": "200000", "data": 1},
    "gateio": {"id": "BTC", "currency": "BTC"},
    "bitget": {"code": "00000", "data": {"serverTime": "1"}},
    "mexc": {},
    "htx": {"status": "ok", "data": 1},
}


@pytest.mark.parametrize("exchange_id", EXCHANGES)
def test_ticker_normalization_preserves_exchange_volume_fields(exchange_id):
    normalized = TickerNormalizer().normalize(
        exchange_id, "BTC/USDT", MOCK_TICKER_FIXTURES[exchange_id],
    )
    assert normalized.volume_base == 2.5
    expected_quote = None if exchange_id in {"coinbase", "kraken"} else 250.0
    assert normalized.volume_quote == expected_quote
    assert normalized.row["volume_24h"] == 2.5
    assert normalized.raw_fields == RAW_FIELDS_FOR_VERIFICATION[exchange_id]


@pytest.mark.parametrize("exchange_id", EXCHANGES)
def test_ticker_row_matches_connector_writer_schema_only(exchange_id):
    row = TickerNormalizer().to_ticker_row(
        exchange_id, "BTC/USDT", MOCK_TICKER_FIXTURES[exchange_id],
    )
    assert set(row) == {
        "ts_utc", "bid", "ask", "last", "volume_24h",
        "change_24h_pct", "source_ts",
    }


@pytest.mark.parametrize("exchange_id", EXCHANGES)
@pytest.mark.asyncio
async def test_rest_probe_accepts_documented_test_fixture(exchange_id):
    class Response:
        status_code = 200

        def json(self):
            return MOCK_REST_PROBE_FIXTURES[exchange_id]

    assert valid_rest_probe(Response(), exchange_id) is True
    module, connector_type = _connector_module_and_type(exchange_id)

    class Client:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, *args, **kwargs):
            return Response()

    with patch.object(module.httpx, "AsyncClient", lambda *args, **kwargs: Client()):
        assert (await connector_type().test_rest()).status == "ok"


@pytest.mark.parametrize("exchange_id", EXCHANGES)
@pytest.mark.asyncio
async def test_rest_probe_rejects_http_success_with_error_payload(exchange_id):
    class Response:
        status_code = 200

        def json(self):
            return ["MOCK", "TEST_FIXTURE invalid payload"]

    assert valid_rest_probe(Response(), exchange_id) is False
    module, connector_type = _connector_module_and_type(exchange_id)

    class Client:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, *args, **kwargs):
            return Response()

    with patch.object(module.httpx, "AsyncClient", lambda *args, **kwargs: Client()):
        result = await connector_type().test_rest()
        assert result.status == "partial"
        assert result.error == "invalid_api_payload"
        assert result.details["payload_valid"] is False


@pytest.mark.parametrize("exchange_id", EXCHANGES)
@pytest.mark.asyncio
async def test_connector_fetch_ticker_raw_returns_dict(exchange_id):
    module, connector_type = _connector_module_and_type(exchange_id)
    payload = MOCK_TICKER_FIXTURES[exchange_id]

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return payload

    class Client:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, *args, **kwargs):
            return Response()

    with patch.object(module.httpx, "AsyncClient", lambda *args, **kwargs: Client()):
        raw = await connector_type().fetch_ticker_raw("BTC/USDT")
    assert isinstance(raw, dict)
    if exchange_id == "gateio":
        assert raw["last"] == "100"


@pytest.mark.parametrize("exchange_id", EXCHANGES)
@pytest.mark.asyncio
async def test_connector_fetch_ticker_raw_returns_none_for_empty_payload(exchange_id):
    module, connector_type = _connector_module_and_type(exchange_id)

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return [] if exchange_id == "gateio" else {}

    class Client:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, *args, **kwargs):
            return Response()

    with patch.object(module.httpx, "AsyncClient", lambda *args, **kwargs: Client()):
        raw = await connector_type().fetch_ticker_raw("BTC/USDT")
    assert raw is None


def test_base_connector_ticker_method_is_optional_for_legacy_subclasses():
    class LegacyConnector(BaseConnector):
        async def test_rest(self):
            return None

        async def test_ws(self, test_symbol=None):
            return None

        async def fetch_markets(self):
            return []

        async def fetch_ohlcv(self, symbol, timeframe, since=None, limit=100):
            return []

        async def fetch_trades(self, symbol, since=None, limit=100):
            return []

        async def fetch_orderbook(self, symbol, limit=20):
            return {}

        async def fetch_derivatives(self, symbol=None):
            return None

    assert asyncio.run(LegacyConnector().fetch_ticker_raw("BTC/USDT")) is None


def test_gateio_list_uses_first_ticker_record():
    record = TickerNormalizer().normalize(
        "gateio", "BTC/USDT", MOCK_TICKER_FIXTURES["gateio"],
    )
    assert record.volume_base == 2.5


def test_kraken_dynamic_pair_uses_second_24_hour_volume():
    normalized = TickerNormalizer().normalize(
        "kraken", "BTC/USD", MOCK_TICKER_FIXTURES["kraken"],
    )
    assert normalized.volume_base == 2.5
    assert normalized.volume_quote is None


def test_extract_path_supports_list_indexes():
    assert extract_path({"data": [{"value": 7}]}, "data.0.value") == 7


@pytest.mark.asyncio
async def test_buffer_drops_oldest_ticker_only():
    buffer = MarketDataBuffer(capacities={"ticker": 1})
    first = BufferItem("ticker", {"n": 1}, "TEST_FIXTURE", "m")
    await buffer.put(first)
    await buffer.put(BufferItem("ticker", {"n": 2}, "TEST_FIXTURE", "m"))
    item = await buffer.get("ticker")
    assert item.payload == {"n": 2}
    assert buffer.dropped_counts["ticker"] == 1
    await item.ack()


@pytest.mark.asyncio
async def test_buffer_drops_oldest_orderbook_only():
    buffer = MarketDataBuffer(capacities={"orderbook": 1})
    await buffer.put(BufferItem("orderbook", {"n": 1}, "TEST_FIXTURE", "m"))
    await buffer.put(BufferItem("orderbook", {"n": 2}, "TEST_FIXTURE", "m"))
    item = await buffer.get("orderbook")
    assert item.payload == {"n": 2}
    await item.ack()


@pytest.mark.asyncio
async def test_trade_queue_waits_instead_of_dropping():
    buffer = MarketDataBuffer(capacities={"trade": 1})
    await buffer.put(BufferItem("trade", {"id": "TEST_FIXTURE-1"}, "TEST_FIXTURE", "m"))
    second = asyncio.create_task(
        buffer.put(BufferItem("trade", {"id": "TEST_FIXTURE-2"}, "TEST_FIXTURE", "m"))
    )
    await asyncio.sleep(0)
    assert not second.done()
    item = await buffer.get("trade")
    await item.ack()
    await second
    assert (await buffer.get("trade")).payload["id"] == "TEST_FIXTURE-2"


@pytest.mark.asyncio
async def test_ohlcv_queue_waits_instead_of_dropping():
    buffer = MarketDataBuffer(capacities={"ohlcv": 1})
    await buffer.put(BufferItem("ohlcv", {"open": 1}, "TEST_FIXTURE", "m"))
    second = asyncio.create_task(
        buffer.put(BufferItem("ohlcv", {"open": 2}, "TEST_FIXTURE", "m"))
    )
    await asyncio.sleep(0)
    assert not second.done()
    item = await buffer.get("ohlcv")
    await item.ack()
    await second
    assert (await buffer.get("ohlcv")).payload["open"] == 2


@pytest.mark.asyncio
async def test_nack_retry_and_dead_letter_are_per_item():
    buffer = MarketDataBuffer(capacities={"trade": 1})
    item = BufferItem("trade", {"id": "TEST_FIXTURE-3"}, "TEST_FIXTURE", "m")
    await buffer.put(item)
    item = await buffer.get("trade")
    await buffer.put(BufferItem(
        "trade", {"id": "TEST_FIXTURE-next"}, "TEST_FIXTURE", "m",
    ))
    assert await item.nack("TEST_FIXTURE transient", max_retries=1)
    item = await buffer.get("trade")
    assert item.retry_count == 1
    assert not await item.nack("TEST_FIXTURE repeated", max_retries=1)
    assert buffer.dead_letters == [item]
    next_item = await buffer.get("trade")
    await next_item.ack()


@pytest.mark.asyncio
async def test_dead_letter_can_be_recovered():
    buffer = MarketDataBuffer(capacities={"trade": 1})
    await buffer.put(BufferItem("trade", {"id": "TEST_FIXTURE-4"}, "TEST_FIXTURE", "m"))
    item = await buffer.get("trade")
    assert not await item.nack("TEST_FIXTURE failure", max_retries=0)
    assert await buffer.recover_dead_letters() == 1
    recovered = await buffer.get("trade")
    assert recovered.retry_count == 0
    await recovered.ack()


@pytest.mark.asyncio
async def test_ack_cannot_settle_item_twice():
    buffer = MarketDataBuffer()
    await buffer.put(BufferItem("ticker", {"last": 1}, "TEST_FIXTURE", "m"))
    item = await buffer.get("ticker")
    await item.ack()
    with pytest.raises(RuntimeError, match="already_settled"):
        await item.ack()


@pytest.mark.asyncio
async def test_rest_and_websocket_rate_buckets_are_independent():
    limiter = RateLimiter()
    rest = limiter._bucket("binance", "rest")
    ws = limiter._bucket("binance", "websocket")
    assert rest is not ws
    assert await limiter.acquire("binance", "rest") == 0
    assert await limiter.acquire("binance", "websocket") == 0


@pytest.mark.asyncio
async def test_stale_detector_rejects_unknown_and_old_timestamps():
    detector = StaleDataDetector(30)
    now = datetime.now(timezone.utc)
    assert detector.is_stale(None, now=now)
    assert detector.is_stale(now - timedelta(seconds=31), now=now)
    class Connector:
        async def fetch_ticker_raw(self, symbol):
            payload = dict(MOCK_TICKER_FIXTURES["binance"])
            payload["closeTime"] = 1
            return payload

    buffer = MarketDataBuffer()
    stream = MarketStream(
        exchange_id="binance", connector=Connector(), buffer=buffer,
        stale_detector=StaleDataDetector(max_age_seconds=1),
    )
    assert await stream.fetch_ticker("BTC/USDT", market_id="TEST_FIXTURE-market") is None
    assert buffer.empty()


def test_stale_detector_accepts_recent_exchange_timestamp():
    detector = StaleDataDetector(30)
    now = datetime.now(timezone.utc)
    assert not detector.is_stale(now - timedelta(seconds=2), now=now)


def test_stream_health_does_not_claim_connection_until_evidence():
    health = StreamHealth()
    assert health.get("TEST_FIXTURE-source").state == HealthState.DISCONNECTED
    health.record_error("TEST_FIXTURE-source", "TEST_FIXTURE timeout")
    assert health.get("TEST_FIXTURE-source").state == HealthState.ERROR


def test_latency_tracker_measures_elapsed_request_time():
    ticks = iter((1.0, 1.025))
    tracker = LatencyTracker(clock=lambda: next(ticks))
    started = tracker.begin()
    sample = tracker.finish("TEST_FIXTURE", "TEST/USDT", started)
    assert sample.request_ms == pytest.approx(25.0)
    assert tracker.samples == [sample]


def test_subscription_manager_deduplicates_and_cleans_unused_subscriptions():
    manager = SubscriptionManager()
    assert manager.subscribe("TEST_FIXTURE", "TEST/USDT") is True
    assert manager.subscribe("TEST_FIXTURE", "TEST/USDT") is False
    assert manager.unsubscribe("TEST_FIXTURE", "TEST/USDT") is False
    assert manager.unsubscribe("TEST_FIXTURE", "TEST/USDT") is True
    assert manager.active() == ()


@pytest.mark.asyncio
async def test_polling_scheduler_prevents_job_overlap_and_stops_cleanly():
    active = maximum = calls = 0

    async def callback():
        nonlocal active, maximum, calls
        active += 1
        maximum = max(maximum, active)
        calls += 1
        await asyncio.sleep(0.01)
        active -= 1

    scheduler = PollingScheduler(rate_limiter=RateLimiter(), max_backoff=0.1)
    assert scheduler.add_job("TEST_FIXTURE-job", "binance", callback, interval=0.005)
    await scheduler.start()
    await asyncio.sleep(0.04)
    await scheduler.stop()
    assert calls >= 2
    assert maximum == 1
    assert not scheduler._tasks
