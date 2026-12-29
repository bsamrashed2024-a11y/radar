from decimal import Decimal
import asyncio
import json

import httpx
import pytest

from radar.b01.liquidity import BookIntegrity, BookValidationError
from radar.b01.okx_spot_depth import (
    OKXDepthHttpError,
    OKXDepthProtocolError,
    OKXSpotDepthAdapter,
    accept_snapshot,
    apply_event,
    build_session,
    parse_depth_event,
    parse_snapshot,
    reconcile_buffered_events,
    validate_snapshot_limit,
)


def rest_snapshot(sequence=10):
    return {
        "code": "0",
        "msg": "",
        "data": [{
            "asks": [["102", "2", "0", "2"], ["103", "3", "0", "1"]],
            "bids": [["100", "2", "0", "2"], ["99", "3", "0", "1"]],
            "ts": "1700000000000",
            "seqId": sequence,
        }],
    }


def ws_event(prev, seq, *, action="update", bids=None, asks=None, inst_id="BTC-USDT"):
    return {
        "arg": {"channel": "books", "instId": inst_id},
        "action": action,
        "data": [{
            "asks": [["102", "1", "0", "1"]] if asks is None else asks,
            "bids": [["100", "0", "0", "0"], ["99.5", "1", "0", "1"]] if bids is None else bids,
            "ts": "1700000000100",
            "checksum": 0,
            "prevSeqId": prev,
            "seqId": seq,
        }],
    }


def test_okx_spot_snapshot_and_incremental_update_use_prev_seq_id():
    session = build_session(market_id="okx-btc-usdt-spot", connection_epoch="epoch-1")
    snapshot = accept_snapshot(session, rest_snapshot(), expected_inst_id="BTC/USDT")
    assert snapshot.sequence_id == 10
    assert snapshot.source_ts.endswith("Z")
    assert session.integrity is BookIntegrity.SYNCED
    assert session.checksum_status == "UNSUPPORTED"

    event = parse_depth_event(ws_event(10, 15), expected_inst_id="BTC-USDT")
    assert apply_event(session, event) == "APPLIED"
    assert session.last_sequence == "15"
    assert session.book.best_bid == Decimal("99.5")
    assert session.book.best_ask == Decimal("102")
    assert session.checksum_status == "UNSUPPORTED"


def test_okx_spot_accepts_empty_same_sequence_heartbeat_without_advancing():
    session = build_session(market_id="m", connection_epoch="epoch-1")
    accept_snapshot(session, rest_snapshot(15), expected_inst_id="BTC-USDT")
    heartbeat = parse_depth_event(
        ws_event(15, 15, bids=[], asks=[]), expected_inst_id="BTC-USDT"
    )
    assert apply_event(session, heartbeat) == "HEARTBEAT"
    assert session.integrity is BookIntegrity.SYNCED
    assert session.last_sequence == "15"
    assert session.book is not None


def test_okx_spot_prev_sequence_mismatch_invalidates_book():
    session = build_session(market_id="m", connection_epoch="epoch-1")
    accept_snapshot(session, rest_snapshot(10), expected_inst_id="BTC-USDT")
    event = parse_depth_event(ws_event(11, 15), expected_inst_id="BTC-USDT")
    with pytest.raises(BookValidationError, match="sequence_gap"):
        apply_event(session, event)
    assert session.integrity is BookIntegrity.GAP_DETECTED
    assert session.book is None
    assert session.last_sequence == "10"


def test_okx_spot_sequence_reset_requires_fresh_snapshot():
    session = build_session(market_id="m", connection_epoch="epoch-1")
    accept_snapshot(session, rest_snapshot(15), expected_inst_id="BTC-USDT")
    event = parse_depth_event(ws_event(15, 3), expected_inst_id="BTC-USDT")
    with pytest.raises(BookValidationError, match="resnapshot_required"):
        apply_event(session, event)
    assert session.integrity is BookIntegrity.GAP_DETECTED
    assert session.book is None


def test_okx_spot_reconciliation_checks_prev_seq_chain_and_ignores_heartbeat():
    book, sequence = reconcile_buffered_events(
        rest_snapshot(10),
        [
            ws_event(8, 15, bids=[["100", "0", "0", "0"], ["99.5", "1", "0", "1"]], asks=[]),
            ws_event(15, 15, bids=[], asks=[]),
            ws_event(15, 18, bids=[], asks=[["101.5", "2", "0", "1"]]),
        ],
        expected_inst_id="BTC-USDT",
    )
    assert sequence == "18"
    assert book.best_bid == Decimal("99.5")
    assert book.best_ask == Decimal("101.5")


def test_okx_spot_reconciliation_rejects_gap_and_sequence_reset():
    with pytest.raises(BookValidationError, match="sequence_gap"):
        reconcile_buffered_events(
            rest_snapshot(10),
            [
                ws_event(8, 15),
                ws_event(17, 20),
            ],
            expected_inst_id="BTC-USDT",
        )
    with pytest.raises(BookValidationError, match="sequence_reset_requires_snapshot"):
        reconcile_buffered_events(
            rest_snapshot(10),
            [ws_event(15, 3)],
            expected_inst_id="BTC-USDT",
        )


@pytest.mark.parametrize("mutation", ["code", "instrument", "deprecated", "crossed", "row_shape"])
def test_okx_spot_snapshot_rejects_malformed_provider_payloads(mutation):
    payload = rest_snapshot()
    if mutation == "code":
        payload["code"] = "50011"
    elif mutation == "instrument":
        with pytest.raises(ValueError, match="spot_instrument_required"):
            parse_snapshot(payload, expected_inst_id="BTC-USDT-SWAP")
        return
    elif mutation == "deprecated":
        payload["data"][0]["bids"][0][2] = "1"
    elif mutation == "crossed":
        payload["data"][0]["asks"][0][0] = "99"
    elif mutation == "row_shape":
        payload["data"][0]["asks"][0] = ["102", "2"]
    with pytest.raises(OKXDepthProtocolError):
        parse_snapshot(payload, expected_inst_id="BTC-USDT")


def test_okx_spot_event_rejects_wrong_channel_instrument_and_unsequenced_changes():
    bad_channel = ws_event(10, 15)
    bad_channel["arg"]["channel"] = "books5"
    with pytest.raises(OKXDepthProtocolError, match="books_channel_required"):
        parse_depth_event(bad_channel, expected_inst_id="BTC-USDT")
    with pytest.raises(OKXDepthProtocolError, match="instrument_mismatch"):
        parse_depth_event(ws_event(10, 15, inst_id="ETH-USDT"), expected_inst_id="BTC-USDT")

    session = build_session(market_id="m", connection_epoch="epoch-1")
    accept_snapshot(session, rest_snapshot(15), expected_inst_id="BTC-USDT")
    unsequenced = parse_depth_event(
        ws_event(15, 15, bids=[["99", "1", "0", "1"]], asks=[]),
        expected_inst_id="BTC-USDT",
    )
    with pytest.raises(BookValidationError, match="unsequenced_nonempty_update"):
        apply_event(session, unsequenced)
    assert session.book is None


def test_okx_spot_limit_and_symbol_validation():
    assert validate_snapshot_limit(400) == 400
    with pytest.raises(ValueError, match="snapshot_limit_must_be_between_1_and_400"):
        validate_snapshot_limit(401)
    with pytest.raises(ValueError, match="spot_instrument_required"):
        OKXSpotDepthAdapter().topic("BTC-USDT-SWAP")


@pytest.mark.asyncio
async def test_okx_spot_snapshot_transport_uses_public_market_books_endpoint():
    requests = []

    async def handler(request):
        requests.append(request)
        return httpx.Response(200, json=rest_snapshot())

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    try:
        payload = await OKXSpotDepthAdapter().fetch_snapshot(
            "BTC/USDT", limit=400, client=client
        )
    finally:
        await client.aclose()
    assert payload["data"][0]["seqId"] == 10
    assert requests[0].url.path == "/api/v5/market/books"
    assert requests[0].url.params["instId"] == "BTC-USDT"
    assert requests[0].url.params["sz"] == "400"
    assert "OK-ACCESS-KEY" not in requests[0].headers


@pytest.mark.asyncio
async def test_okx_spot_transport_preserves_rate_limit_state():
    async def handler(request):
        return httpx.Response(429, headers={"Retry-After": "2"}, json={"code": "50011"})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    try:
        with pytest.raises(OKXDepthHttpError) as error:
            await OKXSpotDepthAdapter().fetch_snapshot("BTC-USDT", client=client)
    finally:
        await client.aclose()
    assert error.value.state == "RATE_LIMITED"
    assert error.value.retry_after == "2"


@pytest.mark.asyncio
async def test_okx_spot_websocket_skips_subscribe_ack_and_sends_books_subscription():
    sent = []

    class FakeWebSocket:
        def __init__(self):
            self.messages = [
                json.dumps({"event": "subscribe", "arg": {"channel": "books", "instId": "BTC-USDT"}}),
                "ping",
                json.dumps(ws_event(-1, 10, action="snapshot", bids=[["100", "2", "0", "1"]], asks=[["102", "2", "0", "1"]])),
            ]

        async def send(self, raw):
            try:
                sent.append(json.loads(raw))
            except json.JSONDecodeError:
                sent.append(raw)

        async def recv(self):
            if self.messages:
                return self.messages.pop(0)
            await asyncio.sleep(30)

    class FakeConnection:
        async def __aenter__(self):
            return FakeWebSocket()

        async def __aexit__(self, exc_type, exc, tb):
            return False

    def fake_connect(*args, **kwargs):
        return FakeConnection()

    stop = asyncio.Event()
    stream = OKXSpotDepthAdapter().events("BTC/USDT", stop, connect=fake_connect)
    event = await asyncio.wait_for(stream.__anext__(), timeout=1)
    assert event.action == "snapshot"
    assert event.sequence_id == 10
    assert sent == [
        {"op": "subscribe", "args": [{"channel": "books", "instId": "BTC-USDT"}]},
        "pong",
    ]
    await stream.aclose()
