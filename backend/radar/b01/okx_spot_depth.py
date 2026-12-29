"""Fixture-tested OKX SPOT books-channel protocol profile.

Uses seqId/prevSeqId only. OKX deprecated the JSON checksum field in 2026;
the adapter therefore never validates or claims a checksum.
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


REST_BASE = "https://www.okx.com"
WS_URL = "wss://ws.okx.com:8443/ws/v5/public"
DEPTH = 400
PROFILE_VERSION = "okx-spot-books-v1"


class OKXDepthProtocolError(ValueError):
    pass


class OKXDepthHttpError(ConnectionError):
    def __init__(self, state: str, status_code: int, retry_after: str | None = None):
        super().__init__(f"{state}:{status_code}")
        self.state = state
        self.status_code = status_code
        self.retry_after = retry_after


def normalize_inst_id(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("inst_id_required")
    if "/" in value:
        parts = value.upper().split("/")
        if len(parts) != 2:
            raise ValueError("spot_instrument_required")
        normalized = "-".join(parts)
    else:
        normalized = value.upper()
    if ":" in normalized or normalized.count("-") != 1:
        raise ValueError("spot_instrument_required")
    base, quote = normalized.split("-", 1)
    allowed = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    if not base or not quote or any(ch not in allowed for ch in base + quote):
        raise ValueError("invalid_okx_spot_instrument")
    return normalized


def _integer(value: Any, field: str, *, minimum: int = 0) -> int:
    if isinstance(value, bool):
        raise OKXDepthProtocolError(f"invalid_{field}")
    if isinstance(value, int):
        parsed = value
    elif isinstance(value, str):
        text = value.strip()
        if not text or (text[0] == "-" and not text[1:].isdigit()) or (
            text[0] != "-" and not text.isdigit()
        ):
            raise OKXDepthProtocolError(f"invalid_{field}")
        parsed = int(text)
    else:
        raise OKXDepthProtocolError(f"invalid_{field}")
    if parsed < minimum:
        raise OKXDepthProtocolError(f"invalid_{field}")
    return parsed


def _timestamp_ms(value: Any) -> str:
    milliseconds = _integer(value, "timestamp")
    try:
        return (
            datetime.fromtimestamp(milliseconds / 1000, tz=timezone.utc)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z")
        )
    except (OverflowError, OSError, ValueError) as exc:
        raise OKXDepthProtocolError("invalid_timestamp") from exc


def _levels(value: Any, field: str, *, allow_zero: bool) -> tuple[tuple[str, str], ...]:
    if not isinstance(value, list):
        raise OKXDepthProtocolError(f"invalid_{field}")
    result = []
    seen = set()
    for entry in value:
        if not isinstance(entry, (list, tuple)) or len(entry) != 4:
            raise OKXDepthProtocolError(f"invalid_{field}_row")
        price_raw, quantity_raw, deprecated_raw, count_raw = entry
        if not all(isinstance(item, str) for item in entry):
            raise OKXDepthProtocolError(f"decimal_strings_required:{field}")
        try:
            price = decimal_value(price_raw, positive=True)
            quantity = (
                decimal_value(quantity_raw, non_negative=True)
                if allow_zero else decimal_value(quantity_raw, positive=True)
            )
            deprecated = decimal_value(deprecated_raw, non_negative=True)
        except ValueError as exc:
            raise OKXDepthProtocolError(f"invalid_{field}_row") from exc
        if deprecated != 0:
            raise OKXDepthProtocolError("deprecated_field_must_be_zero")
        count = _integer(count_raw, "order_count")
        if quantity > 0 and count <= 0:
            raise OKXDepthProtocolError("positive_level_requires_order_count")
        if price in seen:
            raise OKXDepthProtocolError(f"duplicate_{field}_price")
        seen.add(price)
        result.append((price_raw, quantity_raw))
    return tuple(result)


@dataclass(frozen=True)
class OKXDepthSnapshot:
    inst_id: str
    sequence_id: int
    source_ts: str
    book: NormalizedBook


@dataclass(frozen=True)
class OKXDepthEvent:
    inst_id: str
    action: str
    sequence_id: int
    previous_sequence_id: int
    source_ts: str
    bids: tuple[tuple[str, str], ...]
    asks: tuple[tuple[str, str], ...]


def parse_snapshot(payload: dict, *, expected_inst_id: str) -> OKXDepthSnapshot:
    if not isinstance(payload, dict) or payload.get("code") != "0":
        raise OKXDepthProtocolError("provider_snapshot_rejected")
    data = payload.get("data")
    if not isinstance(data, list) or len(data) != 1 or not isinstance(data[0], dict):
        raise OKXDepthProtocolError("single_snapshot_required")
    row = data[0]
    inst_id = normalize_inst_id(expected_inst_id)
    sequence_id = _integer(row.get("seqId"), "sequence_id")
    source_ts = _timestamp_ms(row.get("ts"))
    bids = _levels(row.get("bids"), "bids", allow_zero=False)
    asks = _levels(row.get("asks"), "asks", allow_zero=False)
    try:
        book = normalize_book(bids, asks)
    except BookValidationError as exc:
        if "crossed" in str(exc).lower():
            raise OKXDepthProtocolError("crossed_preopen_book_not_eligible") from exc
        raise OKXDepthProtocolError("invalid_snapshot_book") from exc
    return OKXDepthSnapshot(inst_id, sequence_id, source_ts, book)


def parse_depth_event(payload: dict, *, expected_inst_id: str) -> OKXDepthEvent:
    if not isinstance(payload, dict):
        raise OKXDepthProtocolError("event_must_be_object")
    arg = payload.get("arg")
    if not isinstance(arg, dict) or arg.get("channel") != "books":
        raise OKXDepthProtocolError("books_channel_required")
    inst_id = normalize_inst_id(arg.get("instId"))
    if inst_id != normalize_inst_id(expected_inst_id):
        raise OKXDepthProtocolError("instrument_mismatch")
    action = payload.get("action")
    if action not in {"snapshot", "update"}:
        raise OKXDepthProtocolError("invalid_action")
    data = payload.get("data")
    if not isinstance(data, list) or len(data) != 1 or not isinstance(data[0], dict):
        raise OKXDepthProtocolError("single_book_message_required")
    row = data[0]
    sequence_id = _integer(row.get("seqId"), "sequence_id")
    previous_sequence_id = _integer(
        row.get("prevSeqId"), "previous_sequence_id", minimum=-1
    )
    if action == "snapshot" and previous_sequence_id != -1:
        raise OKXDepthProtocolError("snapshot_prev_sequence_must_be_minus_one")
    if action == "update" and previous_sequence_id < 0:
        raise OKXDepthProtocolError("update_previous_sequence_required")
    source_ts = _timestamp_ms(row.get("ts"))
    allow_zero = action == "update"
    bids = _levels(row.get("bids"), "bids", allow_zero=allow_zero)
    asks = _levels(row.get("asks"), "asks", allow_zero=allow_zero)
    if action == "snapshot":
        try:
            normalize_book(bids, asks)
        except BookValidationError as exc:
            if "crossed" in str(exc).lower():
                raise OKXDepthProtocolError("crossed_preopen_book_not_eligible") from exc
            raise OKXDepthProtocolError("invalid_snapshot_book") from exc
    return OKXDepthEvent(
        inst_id, action, sequence_id, previous_sequence_id, source_ts, bids, asks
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
            raise OKXDepthProtocolError("duplicate_update_price")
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
    def sequence_not_decreasing(previous: str, current: str) -> bool:
        try:
            return int(current) >= int(previous)
        except (TypeError, ValueError):
            return False

    return VenueBookProfile(
        profile_version=PROFILE_VERSION,
        is_next_sequence=sequence_not_decreasing,
        snapshot_covers_first_diff=sequence_not_decreasing,
        checksum_valid=lambda _book, _checksum: None,
        apply_diff=apply_depth_diff,
    )


def build_session(*, market_id: str, connection_epoch: str) -> BookSession:
    if not isinstance(market_id, str) or not market_id.strip():
        raise ValueError("market_id_required")
    return BookSession(market_id, "okx", connection_epoch, build_profile())


def _invalidate(session: BookSession, reason: str) -> None:
    session.integrity = BookIntegrity.GAP_DETECTED
    session.reason = reason
    session.book = None


def accept_snapshot(
    session: BookSession, payload: dict, *, expected_inst_id: str
) -> OKXDepthSnapshot:
    if session.profile is None or session.profile.profile_version != PROFILE_VERSION:
        raise BookValidationError("okx_spot_profile_required")
    session.integrity = BookIntegrity.SYNCING
    session.reason = "snapshot_validation_in_progress"
    session.book = None
    session.last_sequence = None
    session.checksum_status = "UNVERIFIED"
    try:
        snapshot = parse_snapshot(payload, expected_inst_id=expected_inst_id)
    except Exception:
        _invalidate(session, "snapshot_rejected")
        raise
    session.accept_snapshot(
        str(snapshot.sequence_id),
        [(format(level.price, "f"), format(level.quantity, "f")) for level in snapshot.book.bids],
        [(format(level.price, "f"), format(level.quantity, "f")) for level in snapshot.book.asks],
        checksum=None,
    )
    return snapshot


def apply_event(session: BookSession, event: OKXDepthEvent) -> str:
    if session.profile is None or session.profile.profile_version != PROFILE_VERSION:
        raise BookValidationError("okx_spot_profile_required")
    if event.action == "snapshot":
        session.accept_snapshot(event.sequence_id, event.bids, event.asks, checksum=None)
        return "SNAPSHOT_ACCEPTED"
    if session.integrity is not BookIntegrity.SYNCED or session.last_sequence is None:
        raise BookValidationError("initial_snapshot_required")
    previous = int(session.last_sequence)
    if event.previous_sequence_id != previous:
        _invalidate(session, "sequence_gap")
        raise BookValidationError("sequence_gap")
    if event.sequence_id < event.previous_sequence_id:
        _invalidate(session, "sequence_reset_requires_snapshot")
        raise BookValidationError("resnapshot_required")
    if event.sequence_id == event.previous_sequence_id:
        if event.bids or event.asks:
            _invalidate(session, "unsequenced_nonempty_update")
            raise BookValidationError("unsequenced_nonempty_update")
        return "HEARTBEAT"
    session.apply_diff(str(event.sequence_id), event.bids, event.asks, checksum=None)
    return "APPLIED"


def reconcile_buffered_events(
    snapshot_payload: dict,
    buffered_events: Iterable[dict],
    *,
    expected_inst_id: str,
) -> tuple[NormalizedBook, str]:
    snapshot = parse_snapshot(snapshot_payload, expected_inst_id=expected_inst_id)
    parsed = [
        parse_depth_event(event, expected_inst_id=expected_inst_id)
        for event in buffered_events
    ]
    if any(
        event.action == "update"
        and event.sequence_id < event.previous_sequence_id
        for event in parsed
    ):
        raise BookValidationError("sequence_reset_requires_snapshot")
    pending = [event for event in parsed if event.sequence_id > snapshot.sequence_id]
    previous = snapshot.sequence_id
    diffs = []
    for index, event in enumerate(pending):
        if event.action != "update":
            raise BookValidationError("replacement_snapshot_requires_restart")
        if event.sequence_id < event.previous_sequence_id:
            raise BookValidationError("sequence_reset_requires_snapshot")
        if index == 0:
            if not (
                event.previous_sequence_id <= snapshot.sequence_id
                < event.sequence_id
            ):
                raise BookValidationError("snapshot_diff_boundary_mismatch")
        elif event.previous_sequence_id != previous:
            raise BookValidationError("sequence_gap")
        if event.sequence_id == event.previous_sequence_id:
            if event.bids or event.asks:
                raise BookValidationError("unsequenced_nonempty_update")
            continue
        diffs.append((str(event.sequence_id), event.bids, event.asks, None))
        previous = event.sequence_id
    return reconcile_snapshot_and_diffs(
        build_profile(),
        str(snapshot.sequence_id),
        [(format(level.price, "f"), format(level.quantity, "f")) for level in snapshot.book.bids],
        [(format(level.price, "f"), format(level.quantity, "f")) for level in snapshot.book.asks],
        diffs,
        checksum=None,
    )


def validate_snapshot_limit(limit: int) -> int:
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= DEPTH:
        raise ValueError("snapshot_limit_must_be_between_1_and_400")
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


class OKXSpotDepthAdapter:
    """Unauthenticated OKX SPOT books channel; fixture profile only."""

    rest_base = REST_BASE
    websocket_url = WS_URL

    async def fetch_snapshot(
        self,
        inst_id: str,
        *,
        limit: int = DEPTH,
        client: httpx.AsyncClient | None = None,
    ) -> dict:
        normalized = normalize_inst_id(inst_id)
        limit = validate_snapshot_limit(limit)
        params = {"instId": normalized, "sz": limit}
        if client is not None:
            response = await client.get(f"{self.rest_base}/api/v5/market/books", params=params)
            return self._snapshot_response(response, normalized)
        async with httpx.AsyncClient(timeout=10.0) as owned_client:
            response = await owned_client.get(f"{self.rest_base}/api/v5/market/books", params=params)
            return self._snapshot_response(response, normalized)

    @staticmethod
    def _snapshot_response(response: httpx.Response, inst_id: str) -> dict:
        if response.status_code >= 400:
            raise OKXDepthHttpError(
                classify_http_error(response.status_code),
                response.status_code,
                response.headers.get("Retry-After"),
            )
        payload = response.json()
        parse_snapshot(payload, expected_inst_id=inst_id)
        return payload

    def topic(self, inst_id: str) -> dict:
        return {"channel": "books", "instId": normalize_inst_id(inst_id)}

    async def events(
        self,
        inst_id: str,
        stop: asyncio.Event,
        *,
        connect=websockets.connect,
    ) -> AsyncIterator[OKXDepthEvent]:
        normalized = normalize_inst_id(inst_id)
        async with connect(
            self.websocket_url,
            ping_interval=None,
            close_timeout=5,
            max_queue=256,
        ) as websocket:
            await websocket.send(json.dumps({
                "op": "subscribe",
                "args": [self.topic(normalized)],
            }))
            while not stop.is_set():
                receive_task = asyncio.create_task(websocket.recv())
                stop_task = asyncio.create_task(stop.wait())
                done, pending = await asyncio.wait(
                    {receive_task, stop_task},
                    timeout=20,
                    return_when=asyncio.FIRST_COMPLETED,
                )
                for task in pending:
                    task.cancel()
                if pending:
                    await asyncio.gather(*pending, return_exceptions=True)
                if stop_task in done:
                    break
                if not done:
                    await websocket.send("ping")
                    continue
                raw = receive_task.result()
                if isinstance(raw, bytes):
                    raw = raw.decode("utf-8")
                if raw == "pong":
                    continue
                if raw == "ping":
                    await websocket.send("pong")
                    continue
                payload = json.loads(raw)
                if not isinstance(payload, dict):
                    continue
                if payload.get("event") == "error":
                    raise OKXDepthProtocolError("provider_subscription_rejected")
                if payload.get("event") is not None or payload.get("arg") is None:
                    continue
                yield parse_depth_event(payload, expected_inst_id=normalized)
