"""Versioned venue profile contract. Missing/incomplete profiles fail closed."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class ExchangeProfile:
    exchange_id: str
    market_type: str
    profile_version: str
    snapshot_method: str | None
    sequence_policy_id: str | None
    checksum_policy_id: str | None
    depth_limit: int | None
    resync_method: str | None

    def validate_for_orderbook(self) -> None:
        required = (self.exchange_id, self.market_type, self.profile_version,
                    self.snapshot_method, self.sequence_policy_id,
                    self.checksum_policy_id, self.resync_method)
        if not all(required) or self.depth_limit is None or self.depth_limit <= 0:
            raise ValueError("PROFILE_REQUIRED")


@dataclass(frozen=True)
class CapabilityEvidence:
    exchange_id: str
    capability: str
    market_type: str
    profile_version: str
    tested_sha: str
    tested_at: str
    state: str

    def supports(self, *, current_profile_version: str, tested_sha: str) -> bool:
        return (self.state == "SUPPORTED" and self.profile_version == current_profile_version
                and self.tested_sha == tested_sha)


REQUIRED_VENUES = frozenset({
    "binance", "bybit", "okx", "coinbase", "kraken",
    "kucoin", "gateio", "bitget", "mexc", "htx",
})


def validate_profile_registry(payload: dict) -> dict[str, dict[str, str]]:
    if payload.get("manifest_version") != "1" or payload.get("policy") != "FAIL_CLOSED":
        raise ValueError("unsupported_profile_registry_contract")
    venues = payload.get("venues")
    if not isinstance(venues, list):
        raise ValueError("profile_registry_venues_required")
    result = {}
    for venue in venues:
        if not isinstance(venue, dict):
            raise ValueError("invalid_venue_profile_entry")
        exchange_id = venue.get("exchange_id")
        if exchange_id in result or exchange_id not in REQUIRED_VENUES:
            raise ValueError("duplicate_or_unknown_exchange_profile")
        orderbook = venue.get("orderbook")
        derivatives = venue.get("derivatives")
        if orderbook not in {"PROFILE_REQUIRED", "READY_FOR_TEST", "FIXTURE_VERIFIED"}:
            raise ValueError("invalid_orderbook_profile_state")
        if derivatives not in {"ADAPTER_REQUIRED", "READY_FOR_TEST"}:
            raise ValueError("invalid_derivatives_profile_state")
        rest_snapshot = venue.get("rest_snapshot")
        if rest_snapshot not in {"ADAPTER_REQUIRED", "PARSER_FIXTURE_TESTED"}:
            raise ValueError("invalid_rest_snapshot_profile_state")
        result[exchange_id] = {
            "orderbook": orderbook, "derivatives": derivatives,
            "rest_snapshot": rest_snapshot,
        }
    if set(result) != REQUIRED_VENUES:
        raise ValueError("profile_registry_must_cover_all_required_venues")
    return result
