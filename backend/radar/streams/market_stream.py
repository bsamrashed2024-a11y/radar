"""Market data event model, connector bridge, and ticker normalization."""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from radar.streams.buffer import BufferItem, MarketDataBuffer
from radar.streams.stale_data_detector import StaleDataDetector


VOLUME_FIELDS = {
    "binance": ("volume", "quoteVolume"),
    "bybit": ("volume24h", "turnover24h"),
    "okx": ("vol24h", "volCcy24h"),
    "coinbase": ("volume", None),
    "kraken": ("v[1]", None),
    "kucoin": ("vol", "volValue"),
    "gateio": ("base_volume", "quote_volume"),
    "bitget": ("baseVolume", "quoteVolume"),
    "mexc": ("volume", "quoteVolume"),
    "htx": ("amount", "vol"),
}

# Separate from VOLUME_FIELDS so verification refers to the raw stored sample.
RAW_FIELDS_FOR_VERIFICATION = {
    "binance": ("volume", "quoteVolume"),
    "bybit": ("result.list[0].volume24h", "result.list[0].turnover24h"),
    "okx": ("data[0].vol24h", "data[0].volCcy24h"),
    "coinbase": ("volume",),
    "kraken": ("result.<pair>.v[1]",),
    "kucoin": ("data.vol", "data.volValue"),
    "gateio": ("base_volume", "quote_volume"),
    "bitget": ("data[0].baseVolume", "data[0].quoteVolume"),
    "mexc": ("volume", "quoteVolume"),
    "htx": ("tick.amount", "tick.vol"),
}


@dataclass(frozen=True)
class NormalizedTicker:
    row: dict[str, Any]
    volume_base: float | None
    volume_quote: float | None
    raw_fields: tuple[str, ...]


@dataclass(frozen=True)
class MarketEvent:
    exchange_id: str
    symbol: str
    data_type: str
    payload: dict[str, Any]
    source_ts: str | None = None


def extract_path(value: Any, path: str) -> Any:
    """Extract a dotted path; numeric path components index arrays."""
    current = value
    for component in path.split("."):
        if isinstance(current, dict):
            current = current.get(component)
        elif isinstance(current, (list, tuple)) and component.isdigit():
            index = int(component)
            current = current[index] if index < len(current) else None
        else:
            return None
        if current is None:
            return None
    return current


def _number(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return result if math.isfinite(result) else None


def _as_source_timestamp(raw: Any) -> str | None:
    if raw is None or raw == "":
        return None
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        if abs(raw) >= 100_000_000_000:
            raw = raw / 1000
        try:
            return datetime.fromtimestamp(raw, timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        except (OverflowError, OSError, ValueError):
            return None
    if isinstance(raw, str):
        try:
            parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            return parsed.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        except ValueError:
            return None
    return None


def _ticker_record(exchange_id: str, raw: dict[str, Any]) -> dict[str, Any] | None:
    if exchange_id == "kraken":
        result = raw.get("result")
        if not isinstance(result, dict):
            return None
        pair = next((key for key, value in result.items()
                     if key != "last" and isinstance(value, dict)), None)
        return result.get(pair) if pair else None
    if exchange_id == "gateio":
        if isinstance(raw, list):
            first = raw[0] if raw else None
            return first if isinstance(first, dict) else None
        return raw
    paths = {
        "bybit": "result.list.0",
        "okx": "data.0",
        "bitget": "data.0",
        "htx": "tick",
        "kucoin": "data",
    }
    value = extract_path(raw, paths.get(exchange_id, ""))
    return value if isinstance(value, dict) else (raw if not paths.get(exchange_id) else None)


def _value(exchange_id: str, record: dict[str, Any], raw: dict[str, Any], field: str | None) -> Any:
    if not field:
        return None
    if exchange_id == "kraken" and field == "v[1]":
        volume = record.get("v")
        return volume[1] if isinstance(volume, (list, tuple)) and len(volume) > 1 else None
    return record.get(field)


def _source_timestamp(exchange_id: str, record: dict[str, Any], raw: dict[str, Any]) -> str | None:
    candidates = {
        "binance": ("closeTime", "E"),
        "bybit": ("time", "ts"),
        "okx": ("ts",),
        "coinbase": ("time",),
        "kucoin": ("time",),
        "kraken": ("timestamp",),
        "gateio": ("update", "time_ms"),
        "bitget": ("ts",),
        "mexc": ("closeTime", "time"),
        "htx": ("ts", "tick.id"),
    }.get(exchange_id, ())
    for path in candidates:
        value = extract_path(raw, path) if "." in path else record.get(path)
        parsed = _as_source_timestamp(value)
        if parsed is not None:
            return parsed
    return None


class TickerNormalizer:
    def normalize(self, exchange_id: str, symbol: str, raw: dict[str, Any]) -> NormalizedTicker:
        if exchange_id not in VOLUME_FIELDS:
            raise ValueError(f"unsupported_exchange:{exchange_id}")
        if exchange_id == "gateio" and isinstance(raw, list):
            raw = raw[0] if raw and isinstance(raw[0], dict) else {}
        if not isinstance(raw, dict) or not raw:
            raise ValueError("raw_ticker_must_be_nonempty_dict")
        record = _ticker_record(exchange_id, raw)
        if not isinstance(record, dict):
            raise ValueError(f"ticker_payload_invalid:{exchange_id}")

        volume_base_field, volume_quote_field = VOLUME_FIELDS[exchange_id]
        volume_base = _number(_value(exchange_id, record, raw, volume_base_field))
        volume_quote = _number(_value(exchange_id, record, raw, volume_quote_field))
        fields = {
            "binance": ("bidPrice", "askPrice", "lastPrice", "priceChangePercent"),
            "bybit": ("bid1Price", "ask1Price", "lastPrice", "price24hPcnt"),
            "okx": ("bidPx", "askPx", "last", None),
            "coinbase": ("bid", "ask", "price", None),
            "kraken": ("b[0]", "a[0]", "c[0]", None),
            "kucoin": ("buy", "sell", "last", "changeRate"),
            "gateio": ("highest_bid", "lowest_ask", "last", "change_percentage"),
            "bitget": ("bidPr", "askPr", "lastPr", "change24h"),
            "mexc": ("bidPrice", "askPrice", "lastPrice", "priceChangePercent"),
            "htx": ("bid[0]", "ask[0]", "close", None),
        }[exchange_id]

        def field_value(name: str | None) -> float | None:
            if not name:
                return None
            if "[" in name:
                key, raw_index = name[:-1].split("[")
                sequence = record.get(key)
                index = int(raw_index)
                value = sequence[index] if isinstance(sequence, (list, tuple)) and len(sequence) > index else None
                return _number(value)
            return _number(record.get(name))

        change = field_value(fields[3])
        if exchange_id == "kucoin" and change is not None:
            change *= 100
        source_ts = _source_timestamp(exchange_id, record, raw)
        row = {
            "ts_utc": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "bid": field_value(fields[0]),
            "ask": field_value(fields[1]),
            "last": field_value(fields[2]),
            "volume_24h": volume_base,
            "change_24h_pct": change,
            "source_ts": source_ts,
        }
        return NormalizedTicker(
            row=row, volume_base=volume_base, volume_quote=volume_quote,
            raw_fields=RAW_FIELDS_FOR_VERIFICATION[exchange_id],
        )

    def to_ticker_row(self, exchange_id: str, symbol: str, raw: dict[str, Any]) -> dict[str, Any]:
        return self.normalize(exchange_id, symbol, raw).row


class MarketStream:
    """Connector-facing event bridge; it never invents connectivity evidence."""

    def __init__(
        self, *, exchange_id: str, connector: object,
        buffer: MarketDataBuffer, normalizer: TickerNormalizer | None = None,
        stale_detector: StaleDataDetector | None = None,
    ):
        self.exchange_id = exchange_id
        self.connector = connector
        self.buffer = buffer
        self.normalizer = normalizer or TickerNormalizer()
        self.stale_detector = stale_detector or StaleDataDetector()

    async def fetch_ticker(self, symbol: str, *, market_id: str) -> NormalizedTicker | None:
        raw = await self.connector.fetch_ticker_raw(symbol)
        if raw is None:
            return None
        if not isinstance(raw, dict) or not raw:
            raise ValueError("connector_ticker_must_be_nonempty_dict")
        normalized = self.normalizer.normalize(self.exchange_id, symbol, raw)
        if self.stale_detector.is_stale(normalized.row["source_ts"]):
            return None
        await self.buffer.put(BufferItem(
            data_type="ticker", payload=normalized.row, source_id=self.exchange_id,
            market_id=market_id, symbol=symbol,
            source_ts=normalized.row["source_ts"],
            raw_sample=raw,
        ))
        return normalized

    async def publish(self, event: MarketEvent, *, market_id: str) -> None:
        if event.exchange_id != self.exchange_id:
            raise ValueError("event_exchange_mismatch")
        if event.source_ts is None or self.stale_detector.is_stale(event.source_ts):
            return
        await self.buffer.put(BufferItem(
            data_type=event.data_type, payload=event.payload,
            source_id=self.exchange_id, market_id=market_id,
            symbol=event.symbol,
            source_ts=event.source_ts, raw_sample=event.payload,
        ))
