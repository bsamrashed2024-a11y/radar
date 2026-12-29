"""Fixture-tested Bybit SPOT 1000-level order-book protocol profile.

This module implements the public V5 snapshot/delta contract only. Fixture
verification is not live capability evidence and does not enable production
streaming by itself.
"""
from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, AsyncIterator, Iterable

import httpx
import websockets

from radar.b01.decimal_utils import decimal_value
from radar.b01.liquidity import (
    BookIntegrity,
    BookSession,
    BookValidationError,
    Level,
    NormalizedBook,
    VenueBookProfile,
    normalize_book,
    reconcile_snapshot_and_diffs,
)


REST_BASE = "https://api.bybit.com"
WS_URL = "wss://stream.bybit.com/v5/public/spot"
DEPTH = 1000
PROFILE_VERSION = "bybit-spot-depth-v1"


class BybitDepthProtocolError(ValueError):
    pass


class BybitDepthHttpError(ConnectionError):
    def __init__(self, state: str, status_code: int, retry_after: str | None = None):
        super().__init__(f"{state}:{status_code}")
        self.state = state
        self.status_code = status_code
        self.retry_after = retry_after


def normalize_symbol(symbol: str) -> str:
    if not isinstance(symbol, str):
        raise ValueError("symbol_required")
    normalized = symbol.split(":", 1)[0].replace("/", "").upper()
    if not normalized or any(ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789" for ch in normalized):
        raise ValueError("invalid_bybit_spot_symbol")
    return normalized


def _uint(value: Any, field: str) -> int:
    if isinstance(value, bool):
        raise BybitDepthProtocolError(f"invalid_{field}")
    if isinstance(value, int):
        parsed = value
    elif isinstance(value, str) and value.isdigit():
        parsed = int(value)
    else:
        raise BybitDepthProtocolError(f"invalid_{field}")
    if parsed < 0:
        raise BybitDepthProtocolError(f"invalid_{field}")
    return parsed


def _timestamp_ms(value: Any, field: str) -> str:
    milliseconds = _uint(value, field)
    try:
        return (
            datetime.fromtimestamp(milliseconds / 1000, tz=timezone.utc)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z")
        )
    except (OverflowError, OSError, ValueError) as exc:
        raise BybitDepthProtocolError(f"invalid_{field}") from exc


def _levels(value: Any, field: str, *, allow_zero: bool) -> tuple[tuple[str, str], ...]:
    if not isinstance(value, list):
        raise BybitDepthProtocolError(f"invalid_{field}")
    result = []
    seen = set()
    for entry in value:
        if not isinstance(entry, (list, tuple)) or len(entry) != 2:
            raise BybitDepthProtocolError(f"invalid_{field}_level")
        if not isinstance(entry[0], str) or not isinstance(entry[1], str):
            raise BybitDepthProtocolError(f"decimal_strings_required:{field}")
        try:
            price = decimal_value(entry[0], positive=True)
            quantity = (
                decimal_value(entry[1], non_negative=True)
                if allow_zero else decimal_value(entry[1], positive=True)
            )
        except ValueError as exc:
            raise BybitDepthProtocolError(f"invalid_{field}_level") from exc
        if price in seen:
            raise BybitDepthProtocolError(f"duplicate_{field}_price")
        seen.add(price)
        result.append((str(entry[0]), str(entry[1])))
    return tuple(result)


@dataclass(frozen=True)
class BybitDepthSnapshot:
    symbol: str
    update_id: int
    source_ts: str
    matching_engine_ts: str | None
    sequence: int | None
    book: NormalizedBook


@dataclass(frozen=True)
class BybitDepthEvent:
    symbol: str
    event_type: str
    update_id: int
    source_ts: str
    matching_engine_ts: str | None
    sequence: int | None
    bids: tuple[tuple[str, str], ...]
    asks: tuple[tuple[str, str], ...]


def _parse_sequence(value: Any) -> int | None:
    return None if value is None else _uint(value, "cross_sequence")


def parse_snapshot(payload: dict, *, expected_symbol: str | None = None) -> BybitDepthSnapshot:
    if not isinstance(payload, dict):
        raise BybitDepthProtocolError("snapshot_must_be_object")
    if "result" in payload:
        ret_code = payload.get("retCode")
        if isinstance(ret_code, bool) or ret_code not in (0, "0"):
            raise BybitDepthProtocolError("provider_snapshot_rejected")
        data = payload.get("result")
        outer_ts = None
        outer_cts = None
    else:
        if payload.get("type") != "snapshot":
            raise BybitDepthProtocolError("snapshot_type_required")
        data = payload.get("data")
        outer_ts = payload.get("ts")
        outer_cts = payload.get("cts")
    if not isinstance(data, dict):
        raise BybitDepthProtocolError("snapshot_result_required")
    symbol = normalize_symbol(data.get("s"))
    if expected_symbol is not None and symbol != normalize_symbol(expected_symbol):
        raise BybitDepthProtocolError("symbol_mismatch")
    update_id = _uint(data.get("u"), "update_id")
    if update_id <= 0:
        raise BybitDepthProtocolError("snapshot_update_id_required")
    ts = data.get("ts", outer_ts)
    cts = data.get("cts", outer_cts)
    source_ts = _timestamp_ms(ts, "source_timestamp")
    matching_engine_ts = None if cts is None else _timestamp_ms(cts, "matching_engine_timestamp")
    sequence = _parse_sequence(data.get("seq"))
    bids = _levels(data.get("b"), "bids", allow_zero=False)
    asks = _levels(data.get("a"), "asks", allow_zero=False)
    try:
        book = normalize_book(bids, asks)
    except BookValidationError as exc:
        raise BybitDepthProtocolError("invalid_snapshot_book") from exc
    return BybitDepthSnapshot(symbol, update_id, source_ts, matching_engine_ts, sequence, book)


def parse_depth_event(payload: dict, *, expected_symbol: str) -> BybitDepthEvent:
    if not isinstance(payload, dict):
        raise BybitDepthProtocolError("event_must_be_object")
    event_type = payload.get("type")
    if event_type not in {"snapshot", "delta"}:
        raise BybitDepthProtocolError("invalid_event_type")
    symbol = normalize_symbol((payload.get("data") or {}).get("s")) if isinstance(payload.get("data"), dict) else ""
    if not symbol or symbol != normalize_symbol(expected_symbol):
        raise BybitDepthProtocolError("symbol_mismatch")
    expected_topic = f"orderbook.{DEPTH}.{symbol}"
    if payload.get("topic") != expected_topic:
        raise BybitDepthProtocolError("topic_mismatch")
    data = payload["data"]
    update_id = _uint(data.get("u"), "update_id")
    if update_id <= 0:
        raise BybitDepthProtocolError("update_id_required")
    source_ts = _timestamp_ms(payload.get("ts"), "source_timestamp")
    cts_raw = payload.get("cts")
    matching_engine_ts = None if cts_raw is None else _timestamp_ms(cts_raw, "matching_engine_timestamp")
    sequence = _parse_sequence(data.get("seq"))
    allow_zero = event_type == "delta"
    bids = _levels(data.get("b"), "bids", allow_zero=allow_zero)
    asks = _levels(data.get("a"), "asks", allow_zero=allow_zero)
    if event_type == "snapshot":
        try:
            normalize_book(bids, asks)
        except BookValidationError as exc:
            raise BybitDepthProtocolError("invalid_snapshot_book") from exc
    return BybitDepthEvent(
        symbol, event_type, update_id, source_ts, matching_engine_ts,
        sequence, bids, asks,
    )


def _apply_levels(
    existing: Iterable[Level],
    updates: Iterable[tuple[str, str]],
    *,
    descending: bool,
) -> tuple[tuple[str, str], ...]:
    levels = {level.price: level.quantity for level in existing}
    seen = set()
    for raw_price, raw_quantity in updates:
        price = decimal_value(raw_price, positive=True)
        quantity = decimal_value(raw_quantity, non_negative=True)
        if price in seen:
            raise BybitDepthProtocolError("duplicate_diff_price")
        seen.add(price)
        if quantity == 0:
            levels.pop(price, None)
        else:
            levels[price] = quantity
    ordered = sorted(levels.items(), key=lambda item: item[0], reverse=descending)
    return tuple((format(price, "f"), format(quantity, "f")) for price, quantity in ordered)


def apply_depth_diff(book: NormalizedBook, bids, asks):
    return (
        _apply_levels(book.bids, bids, descending=True),
        _apply_levels(book.asks, asks, descending=False),
    )


def build_profile() -> VenueBookProfile:
    def next_update(previous: str, current: str) -> bool:
        try:
            return int(current) == int(previous) + 1
        except (TypeError, ValueError):
            return False

    return VenueBookProfile(
        profile_version=PROFILE_VERSION,
        is_next_sequence=next_update,
        snapshot_covers_first_diff=next_update,
        checksum_valid=lambda _book, _checksum: None,
        apply_diff=apply_depth_diff,
    )


def build_session(*, market_id: str, connection_epoch: str) -> BookSession:
    if not isinstance(market_id, str) or not market_id.strip():
        raise ValueError("market_id_required")
    return BookSession(market_id, "bybit", connection_epoch, build_profile())


def accept_snapshot(
    session: BookSession, payload: dict, *, expected_symbol: str
) -> BybitDepthSnapshot:
    if session.profile is None or session.profile.profile_version != PROFILE_VERSION:
        raise BookValidationError("bybit_spot_profile_required")
    session.integrity = BookIntegrity.SYNCING
    session.reason = "snapshot_validation_in_progress"
    session.book = None
    session.last_sequence = None
    session.checksum_status = "UNVERIFIED"
    try:
        snapshot = parse_snapshot(payload, expected_symbol=expected_symbol)
    except Exception:
        session.integrity = BookIntegrity.GAP_DETECTED
        session.reason = "snapshot_rejected"
        raise
    session.accept_snapshot(
        str(snapshot.update_id),
        [(format(level.price, "f"), format(level.quantity, "f")) for level in snapshot.book.bids],
        [(format(level.price, "f"), format(level.quantity, "f")) for level in snapshot.book.asks],
        checksum=None,
    )
    return snapshot


def apply_event(session: BookSession, event: BybitDepthEvent) -> str:
    if session.profile is None or session.profile.profile_version != PROFILE_VERSION:
        raise BookValidationError("bybit_spot_profile_required")
    if event.event_type == "snapshot":
        session.accept_snapshot(
            str(event.update_id), event.bids, event.asks, checksum=None
        )
        return "SNAPSHOT_ACCEPTED"
    if event.update_id == 1:
        session.integrity = BookIntegrity.GAP_DETECTED
        session.reason = "service_restart_requires_snapshot"
        session.book = None
        session.last_sequence = None
        raise BookValidationError("resnapshot_required")
    if session.integrity is not BookIntegrity.SYNCED or session.last_sequence is None:
        raise BookValidationError("initial_snapshot_required")
    previous = int(session.last_sequence)
    if event.update_id <= previous:
        return "STALE_IGNORED"
    if event.update_id != previous + 1:
        session.integrity = BookIntegrity.GAP_DETECTED
        session.reason = "sequence_gap"
        session.book = None
        raise BookValidationError("sequence_gap")
    session.apply_diff(str(event.update_id), event.bids, event.asks, checksum=None)
    return "APPLIED"


def reconcile_buffered_events(
    snapshot_payload: dict,
    buffered_events: Iterable[dict],
    *,
    expected_symbol: str,
) -> tuple[NormalizedBook, str]:
    snapshot = parse_snapshot(snapshot_payload, expected_symbol=expected_symbol)
    parsed = [
        parse_depth_event(event, expected_symbol=expected_symbol)
        for event in buffered_events
    ]
    if any(event.event_type == "snapshot" or event.update_id == 1 for event in parsed):
        raise BookValidationError("resnapshot_required")
    pending = [event for event in parsed if event.update_id > snapshot.update_id]
    diffs = [
        (str(event.update_id), event.bids, event.asks, None)
        for event in pending
    ]
    return reconcile_snapshot_and_diffs(
        build_profile(),
        str(snapshot.update_id),
        [(format(level.price, "f"), format(level.quantity, "f")) for level in snapshot.book.bids],
        [(format(level.price, "f"), format(level.quantity, "f")) for level in snapshot.book.asks],
        diffs,
        checksum=None,
    )


def validate_snapshot_limit(limit: int) -> int:
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= DEPTH:
        raise ValueError("snapshot_limit_must_be_between_1_and_1000")
    return limit


def classify_http_error(status_code: int) -> str:
    if status_code in {418, 429}:
        return "RATE_LIMITED"
    if status_code == 403:
        return "ACCESS_DENIED"
    if status_code == 451:
        return "GEO_BLOCKED"
    if status_code >= 500:
        return "DEGRADED"
    if status_code >= 400:
        return "ERROR"
    return "CONNECTED"


class BybitSpotDepthAdapter:
    """Unauthenticated Bybit V5 spot depth transport; not auto-enabled."""

    rest_base = REST_BASE
    websocket_url = WS_URL

    async def fetch_snapshot(
        self,
        symbol: str,
        *,
        limit: int = DEPTH,
        client: httpx.AsyncClient | None = None,
    ) -> dict:
        normalized = normalize_symbol(symbol)
        limit = validate_snapshot_limit(limit)
        params = {"category": "spot", "symbol": normalized, "limit": limit}
        if client is not None:
            response = await client.get(f"{self.rest_base}/v5/market/orderbook", params=params)
            return self._snapshot_response(response, normalized)
        async with httpx.AsyncClient(timeout=10.0) as owned_client:
            response = await owned_client.get(f"{self.rest_base}/v5/market/orderbook", params=params)
            return self._snapshot_response(response, normalized)

    @staticmethod
    def _snapshot_response(response: httpx.Response, symbol: str) -> dict:
        if response.status_code >= 400:
            raise BybitDepthHttpError(
                classify_http_error(response.status_code),
                response.status_code,
                response.headers.get("Retry-After"),
            )
        payload = response.json()
        parse_snapshot(payload, expected_symbol=symbol)
        return payload

    def topic(self, symbol: str) -> str:
        return f"orderbook.{DEPTH}.{normalize_symbol(symbol)}"

    def depth_stream_url(self, symbol: str) -> str:
        normalize_symbol(symbol)
        return self.websocket_url

    async def events(
        self,
        symbol: str,
        stop: asyncio.Event,
        *,
        connect=websockets.connect,
    ) -> AsyncIterator[BybitDepthEvent]:
        normalized = normalize_symbol(symbol)
        topic = self.topic(normalized)
        async with connect(
            self.websocket_url,
            ping_interval=20,
            ping_timeout=30,
            close_timeout=5,
            max_queue=256,
        ) as websocket:
            await websocket.send(json.dumps({"op": "subscribe", "args": [topic]}))
            while not stop.is_set():
                receive_task = asyncio.create_task(websocket.recv())
                stop_task = asyncio.create_task(stop.wait())
                done, pending = await asyncio.wait(
                    {receive_task, stop_task},
                    return_when=asyncio.FIRST_COMPLETED,
                )
                for task in pending:
                    task.cancel()
                if pending:
                    await asyncio.gather(*pending, return_exceptions=True)
                if stop_task in done:
                    break
                raw = receive_task.result()
                if isinstance(raw, bytes):
                    raw = raw.decode("utf-8")
                payload = json.loads(raw)
                if not isinstance(payload, dict) or payload.get("topic") is None:
                    continue
                yield parse_depth_event(payload, expected_symbol=normalized)
