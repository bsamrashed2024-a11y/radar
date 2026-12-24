"""Public market WebSocket protocol adapters for supported exchanges."""
from __future__ import annotations
import asyncio, gzip, json, time
from typing import Any, Awaitable, Callable
from urllib.parse import urlencode
import httpx
import websockets

def compact(s: str) -> str:
    return s.replace("/", "").replace("-", "").replace(":", "").upper()

def dashed(s: str) -> str:
    return s.split(":")[0].replace("/", "-").upper()

class Adapter:
    exchange_id = ""
    async def endpoint(self, symbol: str):
        raise NotImplementedError
    def decode(self, message):
        if isinstance(message, bytes):
            try: message = gzip.decompress(message).decode()
            except OSError: message = message.decode()
        value = json.loads(message)
        return value if isinstance(value, dict) else None
    def ack(self, p): return False
    def heartbeat_reply(self, p): return None
    def ticker(self, p): return None
    async def stream(self, symbol: str, callback: Callable[[dict], Awaitable[None]],
                     stop: asyncio.Event, *, connect=websockets.connect, heartbeat_timeout=30):
        url, request = await self.endpoint(symbol)
        async with connect(url, ping_interval=20, ping_timeout=heartbeat_timeout,
                           close_timeout=5, max_queue=256) as ws:
            if request is not None:
                await ws.send(json.dumps(request, separators=(",", ":")))
            acknowledged = request is None
            while not stop.is_set():
                try: raw = await asyncio.wait_for(ws.recv(), timeout=heartbeat_timeout)
                except asyncio.TimeoutError as exc: raise ConnectionError("heartbeat_timeout") from exc
                if isinstance(raw, str) and raw.lower() == "ping":
                    await ws.send("pong")
                    continue
                p = self.decode(raw)
                if p is None: continue
                reply = self.heartbeat_reply(p)
                if reply is not None:
                    await ws.send(json.dumps(reply, separators=(",", ":")))
                    continue
                if self.ack(p): acknowledged = True
                data = self.ticker(p)
                if data is not None:
                    acknowledged = True
                    await callback(data)
            if not acknowledged: raise ConnectionError("subscription_not_acknowledged")

class Binance(Adapter):
    exchange_id="binance"
    async def endpoint(self,s): return "wss://stream.binance.com:9443/ws/"+compact(s).lower()+"@ticker",None
    def ticker(self,p):
        if not all(k in p for k in ("s","b","a","c","v")): return None
        return {"bidPrice":p["b"],"askPrice":p["a"],"lastPrice":p["c"],"volume":p["v"],"quoteVolume":p.get("q"),"priceChangePercent":p.get("P"),"closeTime":p.get("E")}

class Bybit(Adapter):
    exchange_id="bybit"
    def heartbeat_reply(self,p): return {"op":"pong"} if p.get("op")=="ping" else None
    async def endpoint(self,s): return "wss://stream.bybit.com/v5/public/spot",{"op":"subscribe","args":["tickers."+compact(s)]}
    def ack(self,p): return p.get("op")=="subscribe" and p.get("success") is True
    def ticker(self,p):
        d=p.get("data")
        if not p.get("topic","").startswith("tickers.") or not isinstance(d,dict): return None
        return {"result":{"list":[{"bid1Price":d.get("bid1Price"),"ask1Price":d.get("ask1Price"),"lastPrice":d.get("lastPrice"),"volume24h":d.get("volume24h"),"turnover24h":d.get("turnover24h"),"price24hPcnt":d.get("price24hPcnt"),"time":p.get("ts")}]},"time":p.get("ts")}

class OKX(Adapter):
    exchange_id="okx"
    async def endpoint(self,s): return "wss://ws.okx.com:8443/ws/v5/public",{"op":"subscribe","args":[{"channel":"tickers","instId":dashed(s)}]}
    def ack(self,p): return p.get("event")=="subscribe"
    def ticker(self,p):
        if p.get("arg",{}).get("channel")!="tickers" or not p.get("data"): return None
        d=p["data"][0]
        return {"data":[{"bidPx":d.get("bidPx"),"askPx":d.get("askPx"),"last":d.get("last"),"vol24h":d.get("vol24h"),"volCcy24h":d.get("volCcy24h"),"ts":d.get("ts")}]}

class Coinbase(Adapter):
    exchange_id="coinbase"
    async def endpoint(self,s): return "wss://ws-feed.exchange.coinbase.com",{"type":"subscribe","product_ids":[dashed(s)],"channels":["ticker"]}
    def ack(self,p): return p.get("type")=="subscriptions"
    def ticker(self,p):
        if p.get("type")!="ticker": return None
        return {"bid":p.get("best_bid"),"ask":p.get("best_ask"),"price":p.get("price"),"volume":p.get("volume_24h"),"time":p.get("time")}

class Kraken(Adapter):
    exchange_id="kraken"
    async def endpoint(self,s): return "wss://ws.kraken.com/v2",{"method":"subscribe","params":{"channel":"ticker","symbol":[s.split(":")[0]],"snapshot":True}}
    def ack(self,p): return p.get("method")=="subscribe" and p.get("success") is True
    def ticker(self,p):
        if p.get("channel")!="ticker" or not p.get("data"): return None
        d=p["data"][0]; pair=d.get("symbol","BTC/USD").replace("/","")
        return {"result":{pair:{"a":[d.get("ask"),"0","0"],"b":[d.get("bid"),"0","0"],"c":[d.get("last"),"0"],"v":["0",d.get("volume")],"timestamp":d.get("timestamp")}}}

class Kucoin(Adapter):
    exchange_id="kucoin"
    async def endpoint(self,s):
        async with httpx.AsyncClient(timeout=10) as c:
            r=await c.post("https://api.kucoin.com/api/v1/bullet-public"); r.raise_for_status(); p=r.json()
        d=p.get("data",{})
        if p.get("code")!="200000" or not d.get("token"): raise ConnectionError("kucoin_ws_token_unavailable")
        server=d["instanceServers"][0]
        url=server["endpoint"]+"?"+urlencode({"token":d["token"],"connectId":str(time.time_ns())})
        return url,{"type":"subscribe","topic":"/market/ticker:"+dashed(s),"privateChannel":False,"response":True,"id":str(time.time_ns())}
    def ack(self,p): return p.get("type")=="ack"
    def heartbeat_reply(self,p):
        return {"type":"pong","id":p.get("id")} if p.get("type")=="ping" else None
    def ticker(self,p):
        if p.get("type")!="message" or p.get("subject")!="trade.ticker": return None
        d=p.get("data",{})
        return {"data":{"buy":d.get("bestBid"),"sell":d.get("bestAsk"),"last":d.get("price"),"vol":d.get("vol"),"volValue":d.get("volValue"),"changeRate":d.get("changeRate"),"time":d.get("time")}}

class GateIO(Adapter):
    exchange_id="gateio"
    async def endpoint(self,s): return "wss://api.gateio.ws/ws/v4/",{"time":int(time.time()),"channel":"spot.tickers","event":"subscribe","payload":[s.split(":")[0].replace("/", "_").upper()]}
    def ack(self,p): return p.get("channel")=="spot.tickers" and p.get("event")=="subscribe"
    def ticker(self,p):
        if p.get("channel")!="spot.tickers" or p.get("event")!="update" or not isinstance(p.get("result"),dict): return None
        d=p["result"]
        return {"highest_bid":d.get("highest_bid"),"lowest_ask":d.get("lowest_ask"),"last":d.get("last"),"base_volume":d.get("base_volume"),"quote_volume":d.get("quote_volume"),"change_percentage":d.get("change_percentage"),"update":d.get("update")}

class Bitget(Adapter):
    exchange_id="bitget"
    async def endpoint(self,s): return "wss://ws.bitget.com/v2/ws/public",{"op":"subscribe","args":[{"instType":"SPOT","channel":"ticker","instId":compact(s)}]}
    def ack(self,p): return p.get("event")=="subscribe"
    def ticker(self,p):
        if p.get("arg",{}).get("channel")!="ticker" or not p.get("data"): return None
        d=p["data"][0]
        return {"data":[{"bidPr":d.get("bidPr"),"askPr":d.get("askPr"),"lastPr":d.get("lastPr"),"baseVolume":d.get("baseVolume"),"quoteVolume":d.get("quoteVolume"),"change24h":d.get("change24h"),"ts":d.get("ts")}]}

class MEXC(Adapter):
    exchange_id="mexc"
    def heartbeat_reply(self,p): return {"method":"PONG"} if str(p.get("method","")).upper()=="PING" else None
    async def endpoint(self,s): return "wss://wbs-api.mexc.com/ws",{"method":"SUBSCRIPTION","params":["spot@public.ticker.v3.api@"+compact(s)]}
    def ack(self,p): return p.get("id") is not None and ("code" in p or "msg" in p)
    def ticker(self,p):
        if "d" not in p: return None
        d=p["d"]
        return {"bidPrice":d.get("b"),"askPrice":d.get("a"),"lastPrice":d.get("c"),"volume":d.get("v"),"quoteVolume":d.get("q"),"priceChangePercent":d.get("r"),"closeTime":p.get("t")}

class HTX(Adapter):
    exchange_id="htx"
    async def endpoint(self,s): return "wss://api.huobi.pro/ws",{"sub":"market."+compact(s).lower()+".ticker","id":str(time.time_ns())}
    def ack(self,p): return "subbed" in p and p.get("status")=="ok"
    def heartbeat_reply(self,p):
        return {"pong":p["ping"]} if "ping" in p else None
    def ticker(self,p):
        if not p.get("ch","").endswith(".ticker") or not isinstance(p.get("tick"),dict): return None
        d=p["tick"]
        return {"ts":p.get("ts"),"tick":{"bid":[d.get("bid"),d.get("bidSize")],"ask":[d.get("ask"),d.get("askSize")],"close":d.get("close"),"amount":d.get("amount"),"vol":d.get("vol"),"id":d.get("id")}}

ADAPTERS={"binance":Binance,"bybit":Bybit,"okx":OKX,"coinbase":Coinbase,"kraken":Kraken,"kucoin":Kucoin,"gateio":GateIO,"bitget":Bitget,"mexc":MEXC,"htx":HTX}
def build_websocket_adapters():
    return {key: cls() for key,cls in ADAPTERS.items()}
