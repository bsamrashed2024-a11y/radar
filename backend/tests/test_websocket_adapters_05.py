"""Protocol-level tests for all public WebSocket adapter definitions."""
import pytest
from radar.streams.websocket_adapters import ADAPTERS

@pytest.mark.parametrize("exchange_id", tuple(ADAPTERS))
@pytest.mark.asyncio
async def test_exchange_adapter_has_public_endpoint_and_subscription(exchange_id):
    adapter = ADAPTERS[exchange_id]()
    url, request = await adapter.endpoint("BTC/USDT")
    assert url.startswith("wss://")
    assert request is None or isinstance(request, dict)

@pytest.mark.parametrize("exchange_id", tuple(ADAPTERS))
def test_adapter_decodes_only_json_objects(exchange_id):
    adapter = ADAPTERS[exchange_id]()
    assert adapter.decode(b'{"type":"heartbeat"}') == {"type":"heartbeat"}
    assert adapter.decode(b'["not","an","object"]') is None

def test_kucoin_application_ping_is_answered():
    adapter = ADAPTERS["kucoin"]()
    assert adapter.heartbeat_reply({"type":"ping","id":123}) == {"type":"pong","id":123}

def test_htx_application_ping_is_answered():
    adapter = ADAPTERS["htx"]()
    assert adapter.heartbeat_reply({"ping":123}) == {"pong":123}

def test_coinbase_uses_24h_volume_not_last_trade_size():
    adapter = ADAPTERS["coinbase"]()
    row=adapter.ticker({"type":"ticker","best_bid":"1","best_ask":"2","price":"1.5","last_size":"0.01","volume_24h":"100","time":"2026-12-25T00:00:00Z"})
    assert row["volume"] == "100"
