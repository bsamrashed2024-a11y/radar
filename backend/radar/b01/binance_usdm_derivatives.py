"""Fixture-testable Binance USDⓈ-M derivatives public-data adapter.

Public market-data endpoints only. No credentials, account data, or trading
operations. Liquidation stream is a sampled snapshot (largest order per symbol
per 1000 ms), so its records are always PARTIAL and never a complete total.
"""
from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, AsyncIterator

import httpx
import websockets

from radar.b01.decimal_utils import decimal_value, canonical_decimal
from radar.b01.derivatives import (
    FundingObservation,
    OpenInterestObservation,
    liquidation_identity,
)


REST_BASE = "https://fapi.binance.com"
LIQUIDATION_STREAM_URL = "wss://fstream.binance.com/market/ws/!forceOrder@arr"
PERIOD_SECONDS = {
    "5m": 300, "15m": 900, "30m": 1800, "1h": 3600,
    "2h": 7200, "4h": 14400, "6h": 21600, "12h": 43200, "1d": 86400,
}
AMOUNT_UNITS = {"USD", "CONTRACTS", "BASE_ASSET", "QUOTE_ASSET", "OTHER"}


class BinanceDerivativesProtocolError(ValueError):
    pass


class BinanceDerivativesHttpError(ConnectionError):
    def __init__(self, state: str, status_code: int, retry_after: str | None = None):
        super().__init__(f"{state}:{status_code}")
        self.state = state
        self.status_code = status_code
        self.retry_after = retry_after


def _uint(value: Any, field: str) -> int:
    if isinstance(value, bool):
        raise BinanceDerivativesProtocolError(f"invalid_{field}")
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise BinanceDerivativesProtocolError(f"invalid_{field}") from exc
    if parsed < 0 or str(parsed) != str(value):
        raise BinanceDerivativesProtocolError(f"invalid_{field}")
    return parsed


def _decimal_string(value: Any, field: str, *, positive: bool = False,
                    non_negative: bool = False) -> Decimal:
    if not isinstance(value, str):
        raise BinanceDerivativesProtocolError(f"decimal_string_required:{field}")
    try:
        return decimal_value(value, positive=positive, non_negative=non_negative)
    except ValueError as exc:
        raise BinanceDerivativesProtocolError(f"invalid_{field}") from exc


def _iso_utc(milliseconds: int) -> str:
    return datetime.fromtimestamp(milliseconds / 1000, tz=timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def normalize_symbol(symbol: str) -> str:
    if not isinstance(symbol, str):
        raise ValueError("symbol_required")
    normalized = symbol.split(":", 1)[0].replace("/", "").upper()
    if not normalized or any(ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789" for ch in normalized):
        raise ValueError("invalid_binance_symbol")
    return normalized


def period_seconds(period: str) -> int:
    try:
        return PERIOD_SECONDS[period]
    except KeyError as exc:
        raise ValueError("unsupported_binance_period") from exc


def funding_interval_seconds(funding_info: list[dict], symbol: str) -> int | None:
    normalized = normalize_symbol(symbol)
    for row in funding_info:
        if not isinstance(row, dict) or row.get("symbol") != normalized:
            continue
        hours = row.get("fundingIntervalHours")
        if isinstance(hours, bool) or not isinstance(hours, int) or hours <= 0:
            raise BinanceDerivativesProtocolError("invalid_funding_interval_hours")
        return hours * 3600
    # Binance fundingInfo only lists symbols with adjusted interval settings.
    # Missing row means interval is unknown here; do not assume a universal 8h.
    return None


@dataclass(frozen=True)
class BinanceFundingRecord:
    symbol: str
    observation: FundingObservation
    funding_time_ms: int
    source_ts: str
    mark_price: Decimal | None
    rate_type: str
    rate_kind: str = "SETTLED"


def parse_funding_record(payload: dict, *, interval_seconds: int | None = None) -> BinanceFundingRecord:
    if not isinstance(payload, dict):
        raise BinanceDerivativesProtocolError("funding_record_must_be_object")
    symbol = normalize_symbol(payload.get("symbol"))
    rate = _decimal_string(payload.get("fundingRate"), "funding_rate")
    funding_time = _uint(payload.get("fundingTime"), "funding_time")
    mark_raw = payload.get("markPrice")
    mark_price = None if mark_raw is None else _decimal_string(mark_raw, "mark_price", positive=True)
    if interval_seconds is not None and (
        isinstance(interval_seconds, bool) or not isinstance(interval_seconds, int) or interval_seconds <= 0
    ):
        raise BinanceDerivativesProtocolError("invalid_funding_interval")
    observation = FundingObservation.parse(
        canonical_decimal(rate),
        interval_seconds,
        "SIMPLE_PER_INTERVAL" if interval_seconds is not None else None,
    )
    rate_type = payload.get("rateType", "Regular")
    if not isinstance(rate_type, str) or not rate_type:
        raise BinanceDerivativesProtocolError("invalid_funding_rate_type")
    return BinanceFundingRecord(symbol, observation, funding_time, _iso_utc(funding_time), mark_price, rate_type)


@dataclass(frozen=True)
class BinanceOpenInterestRecord:
    symbol: str
    observation: OpenInterestObservation
    source_time_ms: int
    source_ts: str
    provider_notional_raw: Decimal | None = None
    notional_currency: str | None = None


def parse_open_interest(payload: dict) -> BinanceOpenInterestRecord:
    if not isinstance(payload, dict):
        raise BinanceDerivativesProtocolError("open_interest_must_be_object")
    symbol = normalize_symbol(payload.get("symbol"))
    raw = _decimal_string(payload.get("openInterest"), "open_interest", non_negative=True)
    timestamp = _uint(payload.get("time"), "open_interest_time")
    return BinanceOpenInterestRecord(
        symbol, OpenInterestObservation.parse(canonical_decimal(raw), "OTHER"),
        timestamp, _iso_utc(timestamp),
    )


def parse_open_interest_history(payload: dict, *, notional_currency: str | None = None) -> BinanceOpenInterestRecord:
    if not isinstance(payload, dict):
        raise BinanceDerivativesProtocolError("open_interest_history_must_be_object")
    symbol = normalize_symbol(payload.get("symbol"))
    raw = _decimal_string(payload.get("sumOpenInterest"), "sum_open_interest", non_negative=True)
    notional_raw = payload.get("sumOpenInterestValue")
    notional = None if notional_raw is None else _decimal_string(
        notional_raw, "sum_open_interest_value", non_negative=True
    )
    timestamp = _uint(payload.get("timestamp"), "open_interest_timestamp")
    # The API labels these values only as open interest / open interest value;
    # it does not specify native units here. Preserve the quantity as OTHER.
    # Provider value is retained only with an explicit currency from contract
    # metadata; never silently label it USD/USDT.
    typed_currency = notional_currency if notional is not None else None
    observation = OpenInterestObservation.parse(
        canonical_decimal(raw), "OTHER",
        provider_notional=canonical_decimal(notional) if notional is not None and typed_currency else None,
        notional_currency=typed_currency if typed_currency else None,
    )
    return BinanceOpenInterestRecord(
        symbol, observation, timestamp, _iso_utc(timestamp), notional, typed_currency,
    )


@dataclass(frozen=True)
class BinanceLongShortRecord:
    symbol: str
    long_pct: Decimal
    short_pct: Decimal
    provider_ratio: Decimal
    population_definition: str
    period: str
    time_window_seconds: int
    timestamp_ms: int
    source_ts: str


def parse_global_long_short(payload: dict, *, period: str) -> BinanceLongShortRecord:
    if not isinstance(payload, dict):
        raise BinanceDerivativesProtocolError("long_short_record_must_be_object")
    symbol = normalize_symbol(payload.get("symbol"))
    window = period_seconds(period)
    long_fraction = _decimal_string(payload.get("longAccount"), "long_account", non_negative=True)
    short_fraction = _decimal_string(payload.get("shortAccount"), "short_account", non_negative=True)
    ratio = _decimal_string(payload.get("longShortRatio"), "long_short_ratio", non_negative=True)
    if long_fraction > 1 or short_fraction > 1:
        raise BinanceDerivativesProtocolError("long_short_fraction_out_of_range")
    timestamp = _uint(payload.get("timestamp"), "long_short_timestamp")
    return BinanceLongShortRecord(
        symbol, long_fraction * Decimal(100), short_fraction * Decimal(100), ratio,
        "ALL_TRADER_ACCOUNTS", period, window, timestamp, _iso_utc(timestamp),
    )


@dataclass(frozen=True)
class BinanceLiquidationRecord:
    symbol: str
    side: str
    amount: Decimal
    amount_unit: str
    price: Decimal
    source_event_ts: str
    event_time_ms: int
    order_side: str
    provider_event_id: None
    dedupe_key: str
    dedupe_method_version: str
    side_mapping_method: str = "opposite_order_side_v1"
    completeness: str = "SAMPLED_LARGEST_PER_SYMBOL_PER_1000MS"
    data_state: str = "PARTIAL"


def parse_liquidation_event(payload: dict, *, market_id: str, amount_unit: str) -> BinanceLiquidationRecord:
    if not isinstance(payload, dict):
        raise BinanceDerivativesProtocolError("liquidation_event_must_be_object")
    if payload.get("e") != "forceOrder":
        raise BinanceDerivativesProtocolError("not_a_force_order_event")
    # After Binance's UM/CM stream merge, st=1 is USDⓈ-M and st=2 is COIN-M.
    symbol_type = payload.get("st")
    if isinstance(symbol_type, bool) or not isinstance(symbol_type, int) or symbol_type != 1:
        raise BinanceDerivativesProtocolError("not_usdm_liquidation_event")
    order = payload.get("o")
    if not isinstance(order, dict):
        raise BinanceDerivativesProtocolError("liquidation_order_required")
    symbol = normalize_symbol(order.get("s"))
    order_side = order.get("S")
    if order_side not in {"BUY", "SELL"}:
        raise BinanceDerivativesProtocolError("invalid_liquidation_order_side")
    side = "LONG" if order_side == "SELL" else "SHORT"
    if amount_unit not in AMOUNT_UNITS:
        raise BinanceDerivativesProtocolError("liquidation_amount_unit_required")
    amount = _decimal_string(order.get("l"), "last_filled_quantity", positive=True)
    price = _decimal_string(order.get("ap"), "average_price", positive=True)
    event_time = _uint(order.get("T", payload.get("E")), "liquidation_event_time")
    source_ts = _iso_utc(event_time)
    dedupe_key, method = liquidation_identity(
        source_id="binance", market_id=market_id, provider_event_id=None,
        event_timestamp=source_ts, side=side, amount=canonical_decimal(amount),
        amount_unit=amount_unit, price=canonical_decimal(price),
    )
    return BinanceLiquidationRecord(
        symbol, side, amount, amount_unit, price, source_ts, event_time,
        order_side, None, dedupe_key, method,
    )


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


class BinanceUSDMDerivativesAdapter:
    """Public USDⓈ-M REST data plus explicitly sampled liquidation snapshots."""

    rest_base = REST_BASE
    liquidation_stream_url = LIQUIDATION_STREAM_URL

    @staticmethod
    def _validate_limit(limit: int, maximum: int) -> int:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= maximum:
            raise ValueError("invalid_binance_limit")
        return limit

    async def _get(self, path: str, params: dict, client: httpx.AsyncClient | None = None):
        async def perform(active_client):
            response = await active_client.get(f"{self.rest_base}{path}", params=params)
            if response.status_code >= 400:
                retry_after = response.headers.get("Retry-After")
                raise BinanceDerivativesHttpError(
                    classify_http_error(response.status_code), response.status_code, retry_after
                )
            return response.json()
        if client is not None:
            return await perform(client)
        async with httpx.AsyncClient(timeout=10.0) as owned_client:
            return await perform(owned_client)

    async def fetch_funding_info(self, *, client: httpx.AsyncClient | None = None) -> list[dict]:
        payload = await self._get("/fapi/v1/fundingInfo", {}, client)
        if not isinstance(payload, list):
            raise BinanceDerivativesProtocolError("funding_info_must_be_list")
        return payload

    async def fetch_funding_history(self, symbol: str, *, limit: int = 100,
                                    client: httpx.AsyncClient | None = None) -> list[BinanceFundingRecord]:
        symbol = normalize_symbol(symbol)
        limit = self._validate_limit(limit, 1000)
        info = await self.fetch_funding_info(client=client)
        interval = funding_interval_seconds(info, symbol)
        payload = await self._get("/fapi/v1/fundingRate", {"symbol": symbol, "limit": limit}, client)
        if not isinstance(payload, list):
            raise BinanceDerivativesProtocolError("funding_history_must_be_list")
        return [parse_funding_record(row, interval_seconds=interval) for row in payload]

    async def fetch_open_interest(self, symbol: str, *,
                                  client: httpx.AsyncClient | None = None) -> BinanceOpenInterestRecord:
        symbol = normalize_symbol(symbol)
        payload = await self._get("/fapi/v1/openInterest", {"symbol": symbol}, client)
        return parse_open_interest(payload)

    async def fetch_open_interest_history(self, symbol: str, *, period: str = "5m",
                                          limit: int = 30, notional_currency: str | None = None,
                                          client: httpx.AsyncClient | None = None) -> list[BinanceOpenInterestRecord]:
        symbol = normalize_symbol(symbol)
        period_seconds(period)
        limit = self._validate_limit(limit, 500)
        payload = await self._get("/futures/data/openInterestHist",
                                  {"symbol": symbol, "period": period, "limit": limit}, client)
        if not isinstance(payload, list):
            raise BinanceDerivativesProtocolError("open_interest_history_must_be_list")
        return [parse_open_interest_history(row, notional_currency=notional_currency) for row in payload]

    async def fetch_global_long_short(self, symbol: str, *, period: str = "5m",
                                      limit: int = 30,
                                      client: httpx.AsyncClient | None = None) -> list[BinanceLongShortRecord]:
        symbol = normalize_symbol(symbol)
        period_seconds(period)
        limit = self._validate_limit(limit, 500)
        payload = await self._get("/futures/data/globalLongShortAccountRatio",
                                  {"symbol": symbol, "period": period, "limit": limit}, client)
        if not isinstance(payload, list):
            raise BinanceDerivativesProtocolError("long_short_history_must_be_list")
        return [parse_global_long_short(row, period=period) for row in payload]

    async def liquidation_events(self, stop: asyncio.Event, *, amount_unit: str,
                                 market_id_by_symbol: dict[str, str],
                                 connect=websockets.connect) -> AsyncIterator[BinanceLiquidationRecord]:
        """Yield partial sampled liquidation snapshots; not a complete event tape."""
        normalized_market_map = {}
        for raw_symbol, market_id in market_id_by_symbol.items():
            symbol = normalize_symbol(raw_symbol)
            if symbol in normalized_market_map and normalized_market_map[symbol] != market_id:
                raise ValueError("duplicate_normalized_market_symbol")
            normalized_market_map[symbol] = market_id
        async with connect(self.liquidation_stream_url, ping_interval=20,
                           ping_timeout=30, close_timeout=5, max_queue=256) as websocket:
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
                if isinstance(payload, dict) and isinstance(payload.get("data"), dict):
                    payload = payload["data"]
                order = payload.get("o") if isinstance(payload, dict) else None
                symbol = normalize_symbol(order.get("s")) if isinstance(order, dict) else ""
                market_id = normalized_market_map.get(symbol)
                if market_id is None:
                    continue
                yield parse_liquidation_event(payload, market_id=market_id, amount_unit=amount_unit)
