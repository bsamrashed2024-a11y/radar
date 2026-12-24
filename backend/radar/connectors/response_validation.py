"""Exchange-specific checks for public REST connectivity probe payloads."""
from __future__ import annotations

from typing import Any


def _is_object(value: Any) -> bool:
    return isinstance(value, dict)


def _nonempty_list(value: Any) -> bool:
    return isinstance(value, list) and bool(value)


def _valid_payload(exchange_id: str, payload: Any) -> bool:
    if not isinstance(payload, dict):
        return False
    if exchange_id in {"binance", "mexc"}:
        # Both documented ping endpoints return an empty JSON object on success.
        return isinstance(payload, dict) and payload == {}
    if exchange_id == "bybit":
        result = payload.get("result") if _is_object(payload) else None
        return (payload.get("retCode") == 0 and _is_object(result)
                and bool(result.get("timeSecond") or result.get("timeNano")))
    if exchange_id == "okx":
        data = payload.get("data") if _is_object(payload) else None
        return (payload.get("code") == "0" and _nonempty_list(data)
                and _is_object(data[0]) and bool(data[0].get("ts")))
    if exchange_id == "coinbase":
        return (_is_object(payload) and isinstance(payload.get("iso"), str)
                and isinstance(payload.get("epoch"), (int, float)))
    if exchange_id == "kraken":
        result = payload.get("result") if _is_object(payload) else None
        return (_is_object(result) and payload.get("error") == []
                and isinstance(result.get("unixtime"), (int, float))
                and bool(result.get("rfc3339")))
    if exchange_id == "kucoin":
        return (_is_object(payload) and payload.get("code") == "200000"
                and isinstance(payload.get("data"), (int, float)))
    if exchange_id == "gateio":
        return (_is_object(payload)
                and bool(payload.get("id") or payload.get("currency")))
    if exchange_id == "bitget":
        data = payload.get("data") if _is_object(payload) else None
        return (payload.get("code") == "00000" and _is_object(data)
                and bool(data.get("serverTime")))
    if exchange_id == "htx":
        return (_is_object(payload) and payload.get("status") == "ok"
                and isinstance(payload.get("data"), (int, float)))
    return False


def valid_rest_probe(response: Any, exchange_id: str) -> bool:
    """Validate HTTP response content as well as status.

    An undecodable body or an exchange error envelope is not a successful
    connectivity result, even when the HTTP server returned 200.
    """
    try:
        payload = response.json()
    except (AttributeError, TypeError, ValueError):
        return False
    return _valid_payload(exchange_id, payload)
