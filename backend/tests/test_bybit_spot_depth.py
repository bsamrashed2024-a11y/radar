from decimal import Decimal
import asyncio
import json

import httpx
import pytest

from radar.b01.liquidity import BookIntegrity, BookValidationError
from radar.b01.bybit_spot_depth import (
    BybitDepthHttpError,
    BybitDepthProtocolError,
    BybitSpotDepthAdapter,
    accept_snapshot,
    apply_event,
    build_session,
    parse_depth_event,
    parse_snapshot,
    reconcile_buffered_events,
    validate_snapshot_limit,
)


def rest_snapshot(update_id=100):
    return {
        "retCode": 0,
        "retMsg": "OK",
        "result": {
            "s": "BTCUSDT",
            "b": [["100", "2"], ["99", "3"]],
            "a": [["102", "2"], ["103", "3"]],
            "ts": 1_700_000_000_000,
            "u": update_id,
            "seq": 900,
            "cts": 1_699_999_999_999,
        },
        "time": 1_700_000_000_001,
    }


def ws_event(update_id, *, event_type="delta", bids=None, asks=None, symbol="BTCUSDT"):
    return {
        "topic": f"orderbook.1000.{symbol}",
        "type": event_type,
        "ts": 1_700_000_000_100 + update_id,
        "cts": 1_700_000_000_099 + update_id,
        "data": {
            "s": symbol,
            "b": [["100", "0"], ["99.5", "1"]] if bids is None else bids,
            "a": [["102", "1"]] if asks is None else asks,
            "u": update_id,
            "seq": 900 + update_id * 7,
        },
    }


def test_bybit_spot_snapshot_and_delta_use_exact_update_id_and_zero_delete():
    session = build_session(market_id="bybit-btcusdt-spot", connection_epoch="epoch-1")
    snapshot = accept_snapshot(
        session, rest_snapshot(), expected_symbol="BTC/USDT"
    )
    assert snapshot.update_id == 100
    assert snapshot.source_ts.endswith("Z")
    assert session.integrity is BookIntegrity.SYNCED
    assert session.checksum_status == "UNSUPPORTED"

    event = parse_depth_event(ws_event(101), expected_symbol="BTC/USDT")
    assert apply_event(session, event) == "APPLIED"
    assert session.book.best_bid == Decimal("99.5")
    assert session.book.best_ask == Decimal("102")
    assert session.last_sequence == "101"
    assert session.checksum_status == "UNSUPPORTED"


def test_bybit_spot_ignores_duplicate_update_and_invalidates_sequence_gap():
    session = build_session(market_id="m", connection_epoch="epoch-1")
    accept_snapshot(session, rest_snapshot(), expected_symbol="BTCUSDT")
    assert apply_event(session, parse_depth_event(ws_event(101), expected_symbol="BTCUSDT")) == "APPLIED"
    assert apply_event(session, parse_depth_event(ws_event(101), expected_symbol="BTCUSDT")) == "STALE_IGNORED"
    with pytest.raises(BookValidationError, match="sequence_gap"):
        apply_event(session, parse_depth_event(ws_event(103), expected_symbol="BTCUSDT"))
    assert session.integrity is BookIntegrity.GAP_DETECTED
    assert session.book is None
    assert session.last_sequence == "101"  # retain last accepted sequence for diagnostics


def test_bybit_spot_update_id_one_requires_fresh_snapshot():
    session = build_session(market_id="m", connection_epoch="epoch-1")
    accept_snapshot(session, rest_snapshot(), expected_symbol="BTCUSDT")
    with pytest.raises(BookValidationError, match="resnapshot_required"):
        apply_event(session, parse_depth_event(ws_event(1), expected_symbol="BTCUSDT"))
    assert session.integrity is BookIntegrity.GAP_DETECTED
    assert session.book is None


def test_bybit_spot_replacement_snapshot_resets_book_and_sequence():
    session = build_session(market_id="m", connection_epoch="epoch-1")
    accept_snapshot(session, rest_snapshot(100), expected_symbol="BTCUSDT")
    event = ws_event(1, event_type="snapshot", bids=[["90", "2"]], asks=[["91", "3"]])
    assert apply_event(session, parse_depth_event(event, expected_symbol="BTCUSDT")) == "SNAPSHOT_ACCEPTED"
    assert session.last_sequence == "1"
    assert session.book.best_bid == Decimal("90")
    assert session.integrity is BookIntegrity.SYNCED


def test_bybit_spot_snapshot_resync_reconciles_only_contiguous_buffered_updates():
    book, sequence = reconcile_buffered_events(
        rest_snapshot(100),
        [
            ws_event(101, bids=[["100", "0"], ["99.5", "1"]], asks=[]),
            ws_event(102, bids=[], asks=[["101.5", "2"]]),
        ],
        expected_symbol="BTCUSDT",
    )
    assert sequence == "102"
    assert book.best_bid == Decimal("99.5")
    assert book.best_ask == Decimal("101.5")

    with pytest.raises(BookValidationError, match="sequence_gap"):
        reconcile_buffered_events(
            rest_snapshot(100),
            [ws_event(101), ws_event(103)],
            expected_symbol="BTCUSDT",
        )


@pytest.mark.parametrize("mutation", ["ret_code", "symbol", "empty_side", "duplicate_price"])
def test_bybit_spot_snapshot_rejects_malformed_provider_payloads(mutation):
    payload = rest_snapshot()
    if mutation == "ret_code":
        payload["retCode"] = True
    elif mutation == "symbol":
        payload["result"]["s"] = "ETHUSDT"
    elif mutation == "empty_side":
        payload["result"]["a"] = []
    elif mutation == "duplicate_price":
        payload["result"]["b"] = [["100", "1"], ["100.0", "2"]]
    with pytest.raises(BybitDepthProtocolError):
        parse_snapshot(payload, expected_symbol="BTCUSDT")


def test_bybit_spot_event_rejects_topic_symbol_and_numeric_level_mismatch():
    with pytest.raises(BybitDepthProtocolError, match="topic_mismatch"):
        parse_depth_event(dict(ws_event(101), topic="orderbook.50.BTCUSDT"), expected_symbol="BTCUSDT")
    with pytest.raises(BybitDepthProtocolError, match="symbol_mismatch"):
        parse_depth_event(ws_event(101, symbol="ETHUSDT"), expected_symbol="BTCUSDT")
    malformed = ws_event(101, bids=[[100, "1"]])
    with pytest.raises(BybitDepthProtocolError, match="decimal_strings_required"):
        parse_depth_event(malformed, expected_symbol="BTCUSDT")


def test_bybit_spot_limit_and_symbol_validation():
    assert validate_snapshot_limit(1000) == 1000
    with pytest.raises(ValueError, match="snapshot_limit_must_be_between_1_and_1000"):
        validate_snapshot_limit(1001)
    with pytest.raises(ValueError, match="invalid_bybit_spot_symbol"):
        BybitSpotDepthAdapter().topic("ＢＴＣＵＳＤＴ")


@pytest.mark.asyncio
async def test_bybit_spot_snapshot_transport_uses_v5_spot_endpoint_and_limit():
    requests = []

    async def handler(request):
        requests.append(request)
        return httpx.Response(200, json=rest_snapshot())

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    try:
        payload = await BybitSpotDepthAdapter().fetch_snapshot(
            "BTC/USDT", limit=1000, client=client
        )
    finally:
        await client.aclose()

    assert payload["result"]["u"] == 100
    assert requests[0].url.path == "/v5/market/orderbook"
    assert requests[0].url.params["category"] == "spot"
    assert requests[0].url.params["symbol"] == "BTCUSDT"
    assert requests[0].url.params["limit"] == "1000"
    assert "X-BAPI-API-KEY" not in requests[0].headers


@pytest.mark.asyncio
async def test_bybit_spot_transport_preserves_rate_limit_state():
    async def handler(request):
        return httpx.Response(429, headers={"Retry-After": "5"}, json={"retCode": 10006})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    try:
        with pytest.raises(BybitDepthHttpError) as error:
            await BybitSpotDepthAdapter().fetch_snapshot("BTCUSDT", client=client)
    finally:
        await client.aclose()
    assert error.value.state == "RATE_LIMITED"
    assert error.value.retry_after == "5"


@pytest.mark.asyncio
async def test_bybit_spot_websocket_sends_subscription_and_stop_interrupts_receive():
    sent = []

    class FakeWebSocket:
        async def send(self, raw):
            sent.append(json.loads(raw))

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
    stream = BybitSpotDepthAdapter().events(
        "BTC/USDT", stop, connect=fake_connect
    )
    pending = asyncio.create_task(stream.__anext__())
    await asyncio.sleep(0)
    assert sent == [{"op": "subscribe", "args": ["orderbook.1000.BTCUSDT"]}]
    stop.set()
    with pytest.raises(StopAsyncIteration):
        await asyncio.wait_for(pending, timeout=1)
