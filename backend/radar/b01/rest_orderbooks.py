"""Explicit REST-only order-book response profiles for ten exchanges.

These parsers produce point-in-time normalized books only. Provider sequence
hints are retained as opaque references and are never treated as a contiguous
stream sequence. Every result remains UNVERIFIED/PARTIAL.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from radar.b01.decimal_utils import canonical_decimal, decimal_value
from radar.b01.liquidity import NormalizedBook, normalize_book


PROFILE_VERSIONS = {
    "binance": "binance-spot-rest-v1",
    "bybit": "bybit-spot-rest-v1",
    "okx": "okx-spot-rest-v1",
    "coinbase": "coinbase-spot-rest-v1",
    "kraken": "kraken-spot-rest-v1",
    "kucoin": "kucoin-spot-rest-v1",
    "gateio": "gateio-spot-rest-v1",
    "bitget": "bitget-spot-rest-v1",
    "mexc": "mexc-spot-rest-v1",
    "htx": "htx-spot-rest-v1",
}


@dataclass(frozen=True)
class RestOrderbookSnapshot:
    exchange_id: str
    profile_version: str
    depth_limit: int
    book: NormalizedBook
    source_ts: str | None
    provider_snapshot_ref: str | None
    integrity_status: str = "UNVERIFIED"
    checksum_status: str = "UNSUPPORTED"
    data_state: str = "PARTIAL"


def _symbol_key(value: str) -> str:
    return value.replace("/", "").replace("-", "").replace("_", "").split(":", 1)[0].upper()


def _assert_symbol(payload: dict, expected_symbol: str, exchange_id: str) -> None:
    candidate = None
    for key in ("symbol", "s", "instId", "product_id", "currency_pair"):
        if isinstance(payload.get(key), str):
            candidate = payload[key]
            break
    if candidate is None:
        return
    if _symbol_key(candidate) != _symbol_key(expected_symbol):
        # Kraken commonly canonicalizes BTC to XBT. Only accept that one
        # documented base-symbol alias; all other mismatches fail closed.
        expected = _symbol_key(expected_symbol)
        actual = _symbol_key(candidate)
        if exchange_id == "kraken" and expected.startswith("BTC") and actual.startswith("XBT"):
            if expected[3:] == actual[3:]:
                return
        raise ValueError("rest_orderbook_symbol_mismatch")


def _levels(raw: Any, field: str) -> list[tuple[str, str]]:
    if not isinstance(raw, list) or not raw:
        raise ValueError(f"rest_orderbook_{field}_required")
    result = []
    for entry in raw:
        if isinstance(entry, dict):
            price = entry.get("price")
            quantity = entry.get("quantity", entry.get("size", entry.get("amount")))
        elif isinstance(entry, (list, tuple)) and len(entry) >= 2:
            price, quantity = entry[0], entry[1]
        else:
            raise ValueError(f"invalid_rest_orderbook_{field}_level")
        if isinstance(price, float) or isinstance(quantity, float):
            raise ValueError("binary_float_not_accepted")
        p = decimal_value(price, positive=True)
        q = decimal_value(quantity, positive=True)
        result.append((canonical_decimal(p, positive=True), canonical_decimal(q, positive=True)))
    return result


def _iso_ms(value: Any, *, seconds: bool = False) -> str | None:
    if value is None:
        return None
    if isinstance(value, bool) or isinstance(value, float):
        raise ValueError("invalid_rest_orderbook_timestamp")
    try:
        number = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("invalid_rest_orderbook_timestamp") from exc
    if number < 0:
        raise ValueError("invalid_rest_orderbook_timestamp")
    milliseconds = number * 1000 if seconds else number
    return datetime.fromtimestamp(milliseconds / 1000, tz=timezone.utc).isoformat(
        timespec="milliseconds"
    ).replace("+00:00", "Z")


def _iso_text(value: Any) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("invalid_rest_orderbook_timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("invalid_rest_orderbook_timestamp") from exc
    if parsed.tzinfo is None:
        raise ValueError("rest_orderbook_timestamp_timezone_required")
    return parsed.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _unwrap(exchange_id: str, payload: Any) -> dict:
    if not isinstance(payload, dict):
        raise ValueError("rest_orderbook_payload_must_be_object")
    if exchange_id == "okx":
        data = payload.get("data")
        if isinstance(data, list):
            if len(data) != 1 or not isinstance(data[0], dict):
                raise ValueError("ambiguous_okx_orderbook_payload")
            return data[0]
    if exchange_id == "kraken":
        result = payload.get("result") if isinstance(payload.get("result"), dict) else payload
        if "bids" not in result and "asks" not in result:
            candidates = [value for value in result.values() if isinstance(value, dict)]
            if len(candidates) != 1:
                raise ValueError("ambiguous_kraken_orderbook_payload")
            return candidates[0]
        return result
    if exchange_id == "htx" and isinstance(payload.get("tick"), dict):
        return payload["tick"]
    if exchange_id == "bitget" and isinstance(payload.get("data"), dict):
        return payload["data"]
    if exchange_id == "kucoin" and isinstance(payload.get("data"), dict):
        return payload["data"]
    if exchange_id == "bybit" and isinstance(payload.get("result"), dict):
        return payload["result"]
    return payload


def normalize_rest_snapshot(
    exchange_id: str, payload: Any, *, expected_symbol: str, depth_limit: int,
) -> RestOrderbookSnapshot:
    if exchange_id not in PROFILE_VERSIONS:
        raise ValueError("rest_orderbook_profile_required")
    if not isinstance(depth_limit, int) or isinstance(depth_limit, bool) or depth_limit <= 0:
        raise ValueError("positive_rest_orderbook_depth_limit_required")
    body = _unwrap(exchange_id, payload)
    _assert_symbol(body, expected_symbol, exchange_id)

    if exchange_id == "bybit":
        bids, asks = body.get("b", body.get("bids")), body.get("a", body.get("asks"))
        source_ts = _iso_ms(body.get("ts"))
        snapshot_ref = body.get("u", body.get("seq"))
    elif exchange_id == "okx":
        bids, asks = body.get("bids"), body.get("asks")
        source_ts = _iso_ms(body.get("ts"))
        snapshot_ref = body.get("seqId")
    elif exchange_id == "coinbase":
        bids, asks = body.get("bids"), body.get("asks")
        source_ts = _iso_text(body.get("time"))
        snapshot_ref = body.get("sequence")
    elif exchange_id == "kraken":
        bids, asks = body.get("bids"), body.get("asks")
        source_ts = None
        snapshot_ref = body.get("last")
    elif exchange_id == "kucoin":
        bids, asks = body.get("bids"), body.get("asks")
        source_ts = _iso_ms(body.get("time")) if body.get("time") is not None else None
        snapshot_ref = body.get("sequence")
    elif exchange_id == "gateio":
        bids, asks = body.get("bids"), body.get("asks")
        source_ts = _iso_ms(body.get("current"), seconds=True)
        snapshot_ref = body.get("id", body.get("update"))
    elif exchange_id == "bitget":
        bids, asks = body.get("bids"), body.get("asks")
        source_ts = _iso_ms(body.get("ts"))
        snapshot_ref = body.get("seq", body.get("ts"))
    elif exchange_id == "htx":
        bids, asks = body.get("bids"), body.get("asks")
        source_ts = _iso_ms(body.get("ts"))
        snapshot_ref = body.get("version")
    else:  # Binance and MEXC share a documented REST depth shape.
        bids, asks = body.get("bids"), body.get("asks")
        source_ts = _iso_ms(body.get("timestamp")) if body.get("timestamp") is not None else None
        snapshot_ref = body.get("lastUpdateId", body.get("version"))

    full_book = normalize_book(_levels(bids, "bids"), _levels(asks, "asks"))
    selected_bids = full_book.bids[:depth_limit]
    selected_asks = full_book.asks[:depth_limit]
    normalized = NormalizedBook(
        bids=selected_bids, asks=selected_asks,
        best_bid=selected_bids[0].price, best_ask=selected_asks[0].price,
    )
    return RestOrderbookSnapshot(
        exchange_id=exchange_id,
        profile_version=PROFILE_VERSIONS[exchange_id],
        depth_limit=depth_limit,
        book=normalized,
        source_ts=source_ts,
        provider_snapshot_ref=None if snapshot_ref is None else str(snapshot_ref),
    )
