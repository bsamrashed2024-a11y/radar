"""Binance SPOT depth protocol profile and deterministic payload normalizer.

The profile is fixture-tested against Binance's published SPOT depth message
shape. It is NOT a claim of live capability; deployment requires live evidence.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable, Any, AsyncIterator
import asyncio
import json
import httpx
import websockets

from radar.b01.liquidity import (
    BookSession, BookIntegrity, BookValidationError, Level, NormalizedBook,
    VenueBookProfile, normalize_book, reconcile_snapshot_and_diffs,
)
from radar.b01.decimal_utils import decimal_value


def normalize_symbol(symbol: str) -> str:
    if not isinstance(symbol, str):
        raise ValueError("symbol_required")
    normalized = symbol.split(":", 1)[0].replace("/", "").upper()
    if not normalized or any(ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789" for ch in normalized):
        raise ValueError("invalid_binance_symbol")
    return normalized


class BinanceDepthProtocolError(ValueError):
    pass


class BinanceHttpStateError(ConnectionError):
    def __init__(self, state: str, status_code: int, retry_after: str | None = None):
        super().__init__(f"{state}:{status_code}")
        self.state = state
        self.status_code = status_code
        self.retry_after = retry_after


@dataclass(frozen=True)
class BinanceDepthEvent:
    symbol: str
    first_update_id: int
    final_update_id: int
    event_time_ms: int | None
    bids: tuple[tuple[str, str], ...]
    asks: tuple[tuple[str, str], ...]

    @property
    def sequence_id(self) -> str:
        return f"{self.first_update_id}:{self.final_update_id}"


def _normalize_spot_symbol(symbol: str) -> str:
    if not isinstance(symbol, str):
        raise ValueError("invalid_binance_symbol")
    normalized = symbol.split(":", 1)[0].replace("/", "").upper()
    if not normalized or any(ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789" for ch in normalized):
        raise ValueError("invalid_binance_symbol")
    return normalized


def _uint(value: Any, field: str) -> int:
    if isinstance(value, bool):
        raise BinanceDepthProtocolError(f"invalid_{field}")
    try:
        result = int(value)
    except (TypeError, ValueError) as exc:
        raise BinanceDepthProtocolError(f"invalid_{field}") from exc
    if result < 0 or str(result) != str(value):
        raise BinanceDepthProtocolError(f"invalid_{field}")
    return result


def _levels(value: Any, field: str) -> tuple[tuple[str, str], ...]:
    if not isinstance(value, list):
        raise BinanceDepthProtocolError(f"invalid_{field}")
    result = []
    seen = set()
    for entry in value:
        if not isinstance(entry, (list, tuple)) or len(entry) != 2:
            raise BinanceDepthProtocolError(f"invalid_{field}_level")
        if not isinstance(entry[0], str) or not isinstance(entry[1], str):
            raise BinanceDepthProtocolError(f"decimal_strings_required:{field}")
        price = decimal_value(entry[0], positive=True)
        quantity = decimal_value(entry[1], non_negative=True)
        key = format(price.normalize(), "f")
        if key in seen:
            raise BinanceDepthProtocolError(f"duplicate_{field}_price")
        seen.add(key)
        result.append((str(entry[0]), str(entry[1])))
    return tuple(result)


def parse_snapshot(payload: dict) -> tuple[int, NormalizedBook]:
    if not isinstance(payload, dict):
        raise BinanceDepthProtocolError("snapshot_must_be_object")
    update_id = _uint(payload.get("lastUpdateId"), "last_update_id")
    book = normalize_book(_levels(payload.get("bids"), "bids"),
                          _levels(payload.get("asks"), "asks"))
    return update_id, book


def parse_depth_event(payload: dict, *, expected_symbol: str | None = None) -> BinanceDepthEvent:
    if not isinstance(payload, dict) or payload.get("e") != "depthUpdate":
        raise BinanceDepthProtocolError("not_a_depth_update")
    symbol = payload.get("s")
    if not isinstance(symbol, str) or not symbol:
        raise BinanceDepthProtocolError("missing_symbol")
    if expected_symbol and symbol.upper() != _normalize_spot_symbol(expected_symbol):
        raise BinanceDepthProtocolError("symbol_mismatch")
    first_id = _uint(payload.get("U"), "first_update_id")
    final_id = _uint(payload.get("u"), "final_update_id")
    if final_id < first_id:
        raise BinanceDepthProtocolError("reversed_update_range")
    event_time = payload.get("E")
    if event_time is not None:
        event_time = _uint(event_time, "event_time")
    return BinanceDepthEvent(
        symbol=symbol, first_update_id=first_id, final_update_id=final_id,
        event_time_ms=event_time,
        bids=_levels(payload.get("b"), "bids"),
        asks=_levels(payload.get("a"), "asks"),
    )


def _final_id(sequence: str) -> int:
    try:
        return int(str(sequence).split(":")[-1])
    except (TypeError, ValueError) as exc:
        raise BinanceDepthProtocolError("invalid_sequence_identity") from exc


def sequence_covers(previous_final_id: str, event_sequence: str) -> bool:
    previous = _final_id(previous_final_id)
    try:
        first, final = (int(part) for part in event_sequence.split(":", 1))
    except (TypeError, ValueError) as exc:
        raise BinanceDepthProtocolError("invalid_event_sequence") from exc
    return final > previous and first <= previous + 1 <= final


def _apply_levels(existing: Iterable[Level], updates: Iterable[tuple[str, str]],
                  *, descending: bool) -> tuple[tuple[str, str], ...]:
    levels = {level.price: level.quantity for level in existing}
    seen = set()
    for raw_price, raw_quantity in updates:
        price = decimal_value(raw_price, positive=True)
        quantity = decimal_value(raw_quantity, non_negative=True)
        if price in seen:
            raise BinanceDepthProtocolError("duplicate_diff_price")
        seen.add(price)
        if quantity == 0:
            levels.pop(price, None)
        else:
            levels[price] = quantity
    ordered = sorted(levels.items(), key=lambda item: item[0], reverse=descending)
    return tuple((format(price, "f"), format(quantity, "f")) for price, quantity in ordered)


def apply_depth_diff(book: NormalizedBook, bids, asks):
    next_bids = _apply_levels(book.bids, bids, descending=True)
    next_asks = _apply_levels(book.asks, asks, descending=False)
    return next_bids, next_asks


def build_profile() -> VenueBookProfile:
    return VenueBookProfile(
        profile_version="binance-spot-depth-v1",
        is_next_sequence=sequence_covers,
        snapshot_covers_first_diff=sequence_covers,
        checksum_valid=lambda _book, _checksum: None,  # Binance depth stream supplies no book checksum.
        apply_diff=apply_depth_diff,
    )


def build_session(*, market_id: str, source_id: str, connection_epoch: str) -> BookSession:
    return BookSession(market_id, source_id, connection_epoch, build_profile())


def accept_snapshot(session: BookSession, payload: dict) -> None:
    if session.profile is None or session.profile.profile_version != "binance-spot-depth-v1":
        raise BookValidationError("binance_spot_profile_required")
    # Invalidate the previous trusted book before parsing an incoming snapshot.
    # A malformed replacement snapshot must never leave stale depth readable.
    session.integrity = BookIntegrity.SYNCING
    session.reason = "snapshot_validation_in_progress"
    session.book = None
    session.last_sequence = None
    session.checksum_status = "UNVERIFIED"
    try:
        update_id, book = parse_snapshot(payload)
    except Exception:
        session.integrity = BookIntegrity.GAP_DETECTED
        session.reason = "snapshot_rejected"
        raise
    session.accept_snapshot(
        str(update_id),
        [(format(level.price, "f"), format(level.quantity, "f")) for level in book.bids],
        [(format(level.price, "f"), format(level.quantity, "f")) for level in book.asks],
        checksum=None,
    )


def apply_event(session: BookSession, event: BinanceDepthEvent) -> str:
    if session.profile is None or session.profile.profile_version != "binance-spot-depth-v1":
        raise BookValidationError("binance_spot_profile_required")
    if session.last_sequence is None:
        raise BookValidationError("initial_snapshot_required")
    previous = _final_id(session.last_sequence)
    if event.final_update_id <= previous:
        return "STALE_IGNORED"
    if event.first_update_id > previous + 1:
        session.integrity = BookIntegrity.GAP_DETECTED
        session.reason = "sequence_gap"
        session.book = None
        raise BookValidationError("sequence_gap")
    session.apply_diff(
        event.sequence_id, event.bids, event.asks, checksum=None,
    )
    return "APPLIED"


def reconcile_buffered_events(snapshot_payload: dict,
                              buffered_events: Iterable[dict], *,
                              expected_symbol: str | None = None) -> tuple[NormalizedBook, str]:
    snapshot_id, snapshot_book = parse_snapshot(snapshot_payload)
    parsed = [parse_depth_event(event, expected_symbol=expected_symbol) for event in buffered_events]
    parsed = [event for event in parsed if event.final_update_id > snapshot_id]
    diffs = [(event.sequence_id, event.bids, event.asks, None) for event in parsed]
    return reconcile_snapshot_and_diffs(
        build_profile(), str(snapshot_id),
        [(format(x.price, "f"), format(x.quantity, "f")) for x in snapshot_book.bids],
        [(format(x.price, "f"), format(x.quantity, "f")) for x in snapshot_book.asks],
        diffs, checksum=None,
    )


def validate_snapshot_limit(limit: int) -> int:
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 7500:
        raise ValueError("snapshot_limit_must_be_between_1_and_7500")
    return limit


def classify_http_error(status_code: int, retry_after: str | None = None) -> str:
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


class BinanceSpotDepthAdapter:
    """Unauthenticated Binance SPOT depth transport, not auto-enabled by StreamEngine."""
    rest_base = "https://api.binance.com"
    ws_base = "wss://stream.binance.com:9443/ws"

    async def fetch_snapshot(self, symbol: str, *, limit: int,
                             client: httpx.AsyncClient | None = None) -> dict:
        normalized = _normalize_spot_symbol(symbol)
        limit = validate_snapshot_limit(limit)
        params = {"symbol": normalized, "limit": limit}
        if client is not None:
            response = await client.get(f"{self.rest_base}/api/v3/depth", params=params)
            return self._snapshot_response(response)
        async with httpx.AsyncClient(timeout=10.0) as owned_client:
            response = await owned_client.get(f"{self.rest_base}/api/v3/depth", params=params)
            return self._snapshot_response(response)

    @staticmethod
    def _snapshot_response(response: httpx.Response) -> dict:
        if response.status_code >= 400:
            state = classify_http_error(response.status_code, response.headers.get("Retry-After"))
            raise BinanceHttpStateError(state, response.status_code,
                                        response.headers.get("Retry-After"))
        payload = response.json()
        parse_snapshot(payload)
        return payload

    def depth_stream_url(self, symbol: str, *, update_speed: str = "100ms") -> str:
        if update_speed not in {"100ms", "1000ms"}:
            raise ValueError("unsupported_depth_update_speed")
        normalized = _normalize_spot_symbol(symbol).lower()
        return f"{self.ws_base}/{normalized}@depth@{update_speed}"

    async def events(self, symbol: str, stop: asyncio.Event, *,
                     connect=websockets.connect,
                     update_speed: str = "100ms") -> AsyncIterator[BinanceDepthEvent]:
        url = self.depth_stream_url(symbol, update_speed=update_speed)
        async with connect(url, ping_interval=20, ping_timeout=30,
                           close_timeout=5, max_queue=256) as websocket:
            while not stop.is_set():
                receive_task = asyncio.create_task(websocket.recv())
                stop_task = asyncio.create_task(stop.wait())
                done, pending = await asyncio.wait(
                    {receive_task, stop_task}, return_when=asyncio.FIRST_COMPLETED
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
                yield parse_depth_event(payload, expected_symbol=symbol)
