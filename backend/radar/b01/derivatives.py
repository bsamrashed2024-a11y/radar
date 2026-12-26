"""Canonical, semantics-first derivatives normalization."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime, timezone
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
        if notional_currency is not None and (not isinstance(notional_currency, str) or not notional_currency):
            raise ValueError("invalid_open_interest_notional_currency")
        if notional_currency is not None and notional is None:
            raise ValueError("open_interest_notional_value_required_for_currency")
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
                    input_source_ids=(), freshness_policy_id=None,
                    source_timestamps=None, freshness_max_age_seconds=None) -> dict:
    base = {"as_of": as_of, "source_id": source_id,
            "formula_id": formula_id, "formula_version": formula_version}
    if venue_reported is not None:
        if not as_of or not source_id:
            return {"status": LeverageStatus.UNAVAILABLE.value, "value": None,
                    **base, "input_source_ids": [], "reason_code": "venue_leverage_provenance_missing"}
        return {"status": LeverageStatus.VENUE_REPORTED.value,
                "value": canonical_decimal(venue_reported, positive=True),
                **base, "input_source_ids": [source_id], "freshness_evidence": []}
    if computed is None:
        return {"status": LeverageStatus.UNAVAILABLE.value, "value": None,
                **base, "input_source_ids": [], "reason_code": "leverage_source_unavailable"}
    if not (as_of and source_id and formula_id and formula_version):
        return {"status": LeverageStatus.UNAVAILABLE.value, "value": None,
                **base, "input_source_ids": list(input_source_ids),
                "reason_code": "computed_leverage_provenance_missing"}
    if not freshness_policy_id:
        return {"status": LeverageStatus.UNAVAILABLE.value, "value": None,
                **base, "input_source_ids": list(input_source_ids),
                "reason_code": "freshness_policy_missing"}
    if not isinstance(source_timestamps, dict) or not isinstance(freshness_max_age_seconds, dict):
        return {"status": LeverageStatus.UNAVAILABLE.value, "value": None,
                **base, "input_source_ids": list(input_source_ids),
                "reason_code": "freshness_evidence_missing"}
    sources = sorted(set(input_source_ids))
    if not sources or set(source_timestamps) != set(sources) or set(freshness_max_age_seconds) != set(sources):
        return {"status": LeverageStatus.UNAVAILABLE.value, "value": None,
                **base, "input_source_ids": sources,
                "reason_code": "freshness_sources_mismatch"}
    try:
        evaluated_at = datetime.fromisoformat(as_of.replace("Z", "+00:00"))
        if evaluated_at.tzinfo is None:
            raise ValueError("timezone_required")
        evaluated_at = evaluated_at.astimezone(timezone.utc)
        evidence = []
        for input_source in sources:
            maximum = freshness_max_age_seconds[input_source]
            if isinstance(maximum, bool) or not isinstance(maximum, int) or maximum <= 0:
                raise ValueError("invalid_freshness_limit")
            source_time = datetime.fromisoformat(source_timestamps[input_source].replace("Z", "+00:00"))
            if source_time.tzinfo is None:
                raise ValueError("timezone_required")
            age = (evaluated_at - source_time.astimezone(timezone.utc)).total_seconds()
            if age < 0:
                raise ValueError("future_source_timestamp")
            if age > maximum:
                raise ValueError("stale_source")
            evidence.append({"source_id": input_source, "source_ts": source_timestamps[input_source],
                             "age_seconds": round(age, 6), "max_age_seconds": maximum})
    except (AttributeError, TypeError, ValueError) as exc:
        reason = str(exc) if str(exc) in {
            "invalid_freshness_limit", "future_source_timestamp", "stale_source"
        } else "invalid_freshness_evidence"
        return {"status": LeverageStatus.UNAVAILABLE.value, "value": None,
                **base, "input_source_ids": sources, "freshness_policy_id": freshness_policy_id,
                "freshness_evidence": [], "reason_code": reason}
    return {"status": LeverageStatus.COMPUTED.value,
            "value": canonical_decimal(computed, positive=True), **base,
            "input_source_ids": sources, "freshness_policy_id": freshness_policy_id,
            "freshness_evidence": evidence}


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
