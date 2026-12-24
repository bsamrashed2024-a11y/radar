"""Mock-only protocol tests for public WebSocket adapter definitions."""
import pytest
from radar.streams.websocket_adapters import ADAPTERS

class FakeResponse:
    def raise_for_status(self): pass
    def json(self):
        return {"code": "200000", "data": {"token": "TEST_FIXTURE", "instanceServers": [{"endpoint": "wss://ws-api.kucoin.com", "pingInterval": 18000}]}}

class FakeClient:
    def __init__(self, *args, **kwargs): pass
    async def __aenter__(self): return self
    async def __aexit__(self, *args): return False
    async def post(self, *args, **kwargs): return FakeResponse()

@pytest.mark.parametrize("exchange_id", tuple(key for key in ADAPTERS if key != "kucoin"))
@pytest.mark.asyncio
async def test_exchange_adapter_has_public_endpoint_and_subscription(exchange_id):
    url, request = await ADAPTERS[exchange_id]().endpoint("BTC/USDT")
    assert url.startswith("wss://")
    assert request is None or isinstance(request, dict)

@pytest.mark.asyncio
async def test_kucoin_endpoint_uses_mock_public_token(monkeypatch):
    import radar.streams.websocket_adapters as module
    monkeypatch.setattr(module.httpx, "AsyncClient", FakeClient)
    url, request = await ADAPTERS["kucoin"]().endpoint("BTC/USDT")
    assert url.startswith("wss://ws-api.kucoin.com?")
    assert request["topic"] == "/market/ticker:BTC-USDT"

@pytest.mark.parametrize("exchange_id", tuple(ADAPTERS))
def test_adapter_decodes_only_json_objects(exchange_id):
    adapter = ADAPTERS[exchange_id]()
    assert adapter.decode(b'{"type":"heartbeat"}') == {"type": "heartbeat"}
    assert adapter.decode(b'["not","an","object"]') is None

def test_kucoin_application_ping_is_answered():
    assert ADAPTERS["kucoin"]().heartbeat_reply({"type": "ping", "id": 123}) == {"type": "pong", "id": 123}

def test_htx_application_ping_is_answered():
    assert ADAPTERS["htx"]().heartbeat_reply({"ping": 123}) == {"pong": 123}

def test_coinbase_uses_24h_volume_not_last_trade_size():
    row = ADAPTERS["coinbase"]().ticker({"type": "ticker", "last_size": "0.01", "volume_24h": "100"})
    assert row["volume"] == "100"

def test_bybit_and_mexc_json_heartbeats_are_answered():
    assert ADAPTERS["bybit"]().heartbeat_reply({"op": "ping"}) == {"op": "pong"}
    assert ADAPTERS["mexc"]().heartbeat_reply({"method": "PING"}) == {"method": "PONG"}
