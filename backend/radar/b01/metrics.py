"""Versioned deterministic liquidity metric calculations.

All inputs are an already validated normalized book. No target size or depth
band is invented; callers must provide owner-approved values explicitly.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable

from radar.b01.decimal_utils import decimal_value
from radar.b01.liquidity import NormalizedBook, Level, slippage_bps


@dataclass(frozen=True)
class MetricDefinition:
    metric_id: str
    unit: str
    formula_id: str
    formula_version: str
    comparability_key: str


METRIC_REGISTRY = {
    "spread_absolute": MetricDefinition("spread_absolute", "quote_currency_per_base",
        "best_ask_minus_best_bid", "1", "market_id|quote_currency"),
    "mid_price": MetricDefinition("mid_price", "quote_currency_per_base",
        "best_bid_plus_best_ask_over_two", "1", "market_id|quote_currency"),
    "spread_bps": MetricDefinition("spread_bps", "basis_points",
        "spread_over_mid_times_10000", "1", "market_id|quote_currency"),
    "depth_quote": MetricDefinition("depth_quote", "quote_currency",
        "sum_price_times_quantity", "1", "market_id|side|depth_limit"),
    "depth_imbalance": MetricDefinition("depth_imbalance", "ratio",
        "bid_minus_ask_over_bid_plus_ask", "1", "market_id|depth_limit"),
    "slippage_bps": MetricDefinition("slippage_bps", "basis_points",
        "simulated_vwap_impact", "1", "market_id|side|quote_notional"),
}


def compute_spread_metrics(book: NormalizedBook) -> dict[str, Decimal]:
    spread = book.best_ask - book.best_bid
    mid = (book.best_ask + book.best_bid) / Decimal(2)
    if spread <= 0 or mid <= 0:
        raise ValueError("invalid_book_for_spread")
    return {
        "spread_absolute": spread,
        "mid_price": mid,
        "spread_bps": spread / mid * Decimal(10000),
    }


def compute_depth_metrics(book: NormalizedBook, *, depth_limit: int | None = None) -> dict:
    if depth_limit is not None and (isinstance(depth_limit, bool) or depth_limit <= 0):
        raise ValueError("depth_limit_must_be_positive")
    bids = book.bids if depth_limit is None else book.bids[:depth_limit]
    asks = book.asks if depth_limit is None else book.asks[:depth_limit]
    bid_quote = sum((x.price * x.quantity for x in bids), Decimal(0))
    ask_quote = sum((x.price * x.quantity for x in asks), Decimal(0))
    denominator = bid_quote + ask_quote
    return {
        "bid_depth_quote": bid_quote,
        "ask_depth_quote": ask_quote,
        "depth_imbalance": None if denominator == 0 else (bid_quote - ask_quote) / denominator,
        "depth_limit": depth_limit,
        "unit": "QUOTE_CURRENCY",
    }


def compute_slippage(book: NormalizedBook, quote_notional, *, side: str) -> dict:
    levels: Iterable[Level] = book.asks if side == "BUY" else book.bids
    result = slippage_bps(levels, decimal_value(quote_notional, positive=True), side=side)
    return {
        "value": result,
        "unit": "BASIS_POINTS",
        "status": "OK" if result is not None else "insufficient_depth",
        "quote_notional": decimal_value(quote_notional, positive=True),
    }
