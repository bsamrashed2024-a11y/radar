"""StreamEngine WebSocket lifecycle integration using deterministic fixtures."""
import asyncio
from datetime import datetime, timezone
import pytest
from radar.streams.stream_engine import StreamEngine

class FixtureConnector:
    def __init__(self): self.poll_calls = 0
    async def fetch_ticker_raw(self, symbol):
        self.poll_calls += 1
        return None

class FixtureWebSocket:
    async def stream(self, symbol, callback, stop):
        now = int(datetime.now(timezone.utc).timestamp() * 1000)
        await callback({
            "bidPrice": "99", "askPrice": "101", "lastPrice": "100",
            "volume": "2.5", "quoteVolume": "250", "closeTime": now,
        })
        await stop.wait()

@pytest.mark.asyncio
async def test_engine_starts_websocket_for_registered_subscription_and_stops_cleanly():
    connector = FixtureConnector()
    engine = StreamEngine(
        connectors={"binance": connector},
        websocket_adapters={"binance": FixtureWebSocket()},
        market_resolver=lambda exchange, symbol: "TEST_FIXTURE-market",
        poll_interval=60,
    )
    assert engine.subscribe("binance", "BTC/USDT", "TEST_FIXTURE-market")
    await engine.start()
    for _ in range(20):
        if not engine.buffer.empty():
            break
        await asyncio.sleep(0.005)
    assert not engine.buffer.empty()
    item = await engine.buffer.get("ticker")
    assert item.payload["last"] == 100.0
    await item.ack()
    await engine.stop()
    assert engine._ws_tasks == {}
    assert engine._ws_active == set()
