"""Canonical, semantics-first derivatives normalization."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
import hashlib
import json
from typing import Mapping

from radar.b01.decimal_utils import decimal_value, canonical_decimal


class LeverageStatus(str, Enum):
    VENUE_REPORTED = "VENUE_REPORTED"
    COMPUTED = "COMPUTED"
    UNAVAILABLE = "UNAVAILABLE"


@dataclass(frozen=True)
class FundingObservation:
    rate: Decimal
    interval_seconds: int | None
    convention: str | None
    next_funding_ts: str | None = None

    @classmethod
    def parse(cls, rate, interval_seconds=None, convention=None, next_funding_ts=None):
        value = decimal_value(rate)
        if interval_seconds is not None and (
            isinstance(interval_seconds, bool) or not isinstance(interval_seconds, int) or interval_seconds <= 0
        ):
            raise ValueError("invalid_funding_interval")
        return cls(value, interval_seconds, convention, next_funding_ts)

    def annualized_simple_rate(self) -> Decimal:
        if self.interval_seconds is None or self.convention != "SIMPLE_PER_INTERVAL":
            raise ValueError("funding_annualization_semantics_required")
        periods = Decimal(365 * 24 * 60 * 60) / Decimal(self.interval_seconds)
        return self.rate * periods


@dataclass(frozen=True)
class OpenInterestObservation:
    raw_value: Decimal
    raw_unit: str
    provider_notional: Decimal | None = None
    notional_currency: str | None = None

    @classmethod
    def parse(cls, raw_value, raw_unit, provider_notional=None, notional_currency=None):
        allowed = {"CONTRACTS", "BASE_ASSET", "QUOTE_ASSET", "USD", "OTHER"}
        if raw_unit not in allowed:
            raise ValueError("unknown_open_interest_unit")
        notional = None if provider_notional is None else decimal_value(provider_notional, non_negative=True)
        if notional is not None and not notional_currency:
            raise ValueError("notional_currency_required")
        return cls(decimal_value(raw_value, non_negative=True), raw_unit, notional, notional_currency)


def comparable(left: Mapping[str, object] | None, right: Mapping[str, object] | None) -> bool:
    required = ("contract_type", "settlement_currency", "contract_multiplier",
                "funding_interval_seconds", "population_definition", "unit", "time_window_seconds")
    if not left or not right:
        return False
    return all(left.get(key) is not None and right.get(key) is not None
               and left.get(key) == right.get(key) for key in required)


def aggregate_values(values: list[tuple[Decimal, Mapping[str, object]]]) -> Decimal:
    if not values:
        raise ValueError("no_values")
    key = values[0][1]
    if any(not comparable(key, candidate) for _, candidate in values[1:]):
        raise ValueError("NOT_COMPARABLE")
    return sum((value for value, _ in values), Decimal(0))


def leverage_result(*, venue_reported=None, computed=None, as_of=None,
                    source_id=None, formula_id=None, formula_version=None,
                    inputs_fresh=False) -> dict:
    if venue_reported is not None and as_of and source_id:
        return {"status": LeverageStatus.VENUE_REPORTED.value,
                "value": canonical_decimal(venue_reported, positive=True),
                "as_of": as_of, "source_id": source_id,
                "formula_id": None, "formula_version": None}
    if computed is not None and inputs_fresh and formula_id and formula_version and as_of and source_id:
        return {"status": LeverageStatus.COMPUTED.value,
                "value": canonical_decimal(computed, positive=True),
                "as_of": as_of, "source_id": source_id,
                "formula_id": formula_id, "formula_version": formula_version}
    return {"status": LeverageStatus.UNAVAILABLE.value,
            "value": None, "as_of": as_of, "source_id": source_id,
            "formula_id": formula_id, "formula_version": formula_version}


def liquidation_identity(*, source_id: str, market_id: str, provider_event_id: str | None,
                         event_timestamp: str, side: str, amount, amount_unit: str,
                         price=None, provider_sequence: str | None = None) -> tuple[str, str]:
    """Return source-scoped deterministic dedupe identity and method version.

    A provider ID is preferred only when supplied by the adapter/profile. The
    fallback is explicitly heuristic and its collision limitations must remain
    visible in the caller's evidence record.
    """
    if not source_id or not market_id or not event_timestamp:
        raise ValueError("liquidation_identity_fields_required")
    if provider_event_id:
        return f"provider:{market_id}:{provider_event_id}", "provider-id-v1"
    payload = {
        "source_id": source_id, "market_id": market_id,
        "event_timestamp": event_timestamp, "side": side,
        "amount": canonical_decimal(amount, non_negative=True),
        "amount_unit": amount_unit,
        "price": None if price is None else canonical_decimal(price, positive=True),
        "provider_sequence": provider_sequence,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return "heuristic:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest(), "composite-sha256-v1"
