"""Real, read-only public ticker probe for the new StreamEngine WS adapters.

This runs on the GitHub-hosted runner, not on the user's Yemen ISP.
Failures are recorded per exchange and do not turn a network limitation into
a code-test failure. No credentials, trading actions, or VPN are used.
"""
from __future__ import annotations
import asyncio, json, platform, sys
from datetime import datetime, timezone
from pathlib import Path
from radar.streams.websocket_adapters import build_websocket_adapters

SYMBOLS = {
    "binance":"BTC/USDT", "bybit":"BTC/USDT", "okx":"BTC/USDT",
    "coinbase":"BTC/USD", "kraken":"BTC/USD", "kucoin":"BTC/USDT",
    "gateio":"BTC/USDT", "bitget":"BTC/USDT", "mexc":"BTC/USDT",
    "htx":"BTC/USDT",
}

async def probe(exchange_id, adapter, timeout=18):
    stop=asyncio.Event()
    received=asyncio.Event()
    payload_holder={}
    async def on_ticker(payload):
        if isinstance(payload,dict) and payload:
            payload_holder["keys"]=sorted(payload.keys())
            received.set()
            stop.set()
    task=asyncio.create_task(adapter.stream(SYMBOLS[exchange_id],on_ticker,stop))
    try:
        await asyncio.wait_for(received.wait(),timeout=timeout)
        await asyncio.wait_for(task,timeout=3)
        return {"exchange":exchange_id,"status":"ok","first_ticker_received":True,
                "payload_keys":payload_holder.get("keys",[])}
    except Exception as exc:
        task.cancel()
        await asyncio.gather(task,return_exceptions=True)
        return {"exchange":exchange_id,"status":"unavailable_or_timeout",
                "first_ticker_received":False,"error":f"{type(exc).__name__}: {exc}"}
    finally:
        stop.set()
        if not task.done():
            task.cancel()
            await asyncio.gather(task,return_exceptions=True)

async def main():
    adapters=build_websocket_adapters()
    results=await asyncio.gather(*(probe(k,v) for k,v in adapters.items()))
    report={"probe_type":"REAL_STREAMENGINE_WEBSOCKET_TICKER_PROBE",
            "network_location":"GitHub-hosted runner; not Yemen ISP",
            "timestamp_utc":datetime.now(timezone.utc).isoformat(),
            "python":sys.version,"platform":platform.platform(),
            "results":results,
            "summary":{"received":sum(x["first_ticker_received"] for x in results),
                       "total":len(results)}}
    Path("stream-websocket-connectivity.json").write_text(
        json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report["summary"],ensure_ascii=False))
    for item in results: print(json.dumps(item,ensure_ascii=False,sort_keys=True))

if __name__=="__main__":
    asyncio.run(main())
