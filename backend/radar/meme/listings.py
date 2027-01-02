"""Immutable listing observations and point-in-time reconciliation.

This module normalizes listing evidence only. It does not discover tokens,
poll exchanges, score meme risk, infer legitimacy, or recommend trading.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal


class ListingContractError(ValueError):
    """Raised when listing identity, provenance or temporal data is invalid."""


ListingStatus = Literal["ANNOUNCED", "ACTIVE", "SUSPENDED", "DELISTED", "UNVERIFIED"]
_ALLOWED_ORIGIN = {"LIVE", "DELAYED", "MOCK", "TEST_FIXTURE", "UNKNOWN"}
_ALLOWED_DATA_STATE = {"LIVE", "DELAYED", "MOCK", "TEST_FIXTURE", "PARTIAL", "UNVERIFIED"}
_ALLOWED_CAPABILITY = {"SUPPORTED", "PARTIAL", "ADAPTER_REQUIRED", "UNVERIFIED"}


@dataclass(frozen=True, slots=True)
class ListingObservation:
    observation_id: str
    exchange_id: str
    market_id: str
    base_asset_id: str
    quote_asset_id: str
    base_symbol: str
    quote_symbol: str
    listing_status: ListingStatus
    source_id: str
    source_reference: str
    source_ts: datetime
    first_seen_at: datetime
    received_at: datetime
    ingested_at: datetime
    evaluated_at: datetime
    listed_at: datetime | None
    origin: str
    data_state: str
    capability_status: str
    completeness: str
    payload_sha256: str
    limitations: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ListingSnapshot:
    as_of: datetime
    observations: tuple[ListingObservation, ...]
    conflicted_listing_keys: tuple[tuple[str, str, str, str], ...]
    duplicate_observation_ids: tuple[str, ...]
    limitations: tuple[str, ...]


def _utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ListingContractError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


def validate_listing(item: ListingObservation) -> ListingObservation:
    if not isinstance(item, ListingObservation):
        raise ListingContractError("listing_observation_required")
    required = (
        item.observation_id, item.exchange_id, item.market_id, item.base_asset_id,
        item.quote_asset_id, item.base_symbol, item.quote_symbol, item.source_id,
        item.source_reference, item.completeness,
    )
    if any(not isinstance(value, str) or not value.strip() for value in required):
        raise ListingContractError("listing_identity_or_provenance_missing")
    if item.base_symbol != item.base_symbol.upper() or item.quote_symbol != item.quote_symbol.upper():
        raise ListingContractError("listing_symbols_must_be_canonical_uppercase")
    if item.base_asset_id == item.quote_asset_id:
        raise ListingContractError("listing_assets_must_differ")
    if item.listing_status not in {"ANNOUNCED", "ACTIVE", "SUSPENDED", "DELISTED", "UNVERIFIED"}:
        raise ListingContractError("listing_status_invalid")
    if item.origin not in _ALLOWED_ORIGIN or item.data_state not in _ALLOWED_DATA_STATE:
        raise ListingContractError("listing_data_state_invalid")
    expected_data_state = {
        "LIVE": "LIVE", "DELAYED": "DELAYED", "MOCK": "MOCK",
        "TEST_FIXTURE": "TEST_FIXTURE", "UNKNOWN": "UNVERIFIED",
    }[item.origin]
    if item.data_state != expected_data_state:
        raise ListingContractError("listing_origin_data_state_mismatch")
    if item.capability_status not in _ALLOWED_CAPABILITY:
        raise ListingContractError("listing_capability_status_invalid")
    if not isinstance(item.payload_sha256, str) or len(item.payload_sha256) != 64 or any(ch not in "0123456789abcdef" for ch in item.payload_sha256.lower()):
        raise ListingContractError("listing_payload_hash_invalid")
    if not isinstance(item.limitations, tuple) or any(not isinstance(value, str) or not value.strip() for value in item.limitations):
        raise ListingContractError("listing_limitations_invalid")
    source_ts = _utc(item.source_ts, "source_ts")
    first_seen = _utc(item.first_seen_at, "first_seen_at")
    received = _utc(item.received_at, "received_at")
    ingested = _utc(item.ingested_at, "ingested_at")
    evaluated = _utc(item.evaluated_at, "evaluated_at")
    if not source_ts <= first_seen <= received <= ingested <= evaluated:
        raise ListingContractError("listing_lifecycle_timestamps_not_monotonic")
    if item.listed_at is not None:
        _utc(item.listed_at, "listed_at")
    return item


def listings_as_of(
    observations: tuple[ListingObservation, ...] | list[ListingObservation],
    *,
    as_of: datetime,
) -> ListingSnapshot:
    if not isinstance(observations, (tuple, list)):
        raise ListingContractError("listing_collection_invalid")
    instant = _utc(as_of, "as_of")
    by_id: dict[str, ListingObservation] = {}
    duplicates: list[str] = []
    for item in observations:
        validate_listing(item)
        previous = by_id.get(item.observation_id)
        if previous is not None:
            if previous.payload_sha256 != item.payload_sha256:
                raise ListingContractError("listing_observation_id_payload_conflict")
            duplicates.append(item.observation_id)
            continue
        by_id[item.observation_id] = item

    visible = [
        item for item in by_id.values()
        if _utc(item.source_ts, "source_ts") <= instant
        and _utc(item.first_seen_at, "first_seen_at") <= instant
        and _utc(item.ingested_at, "ingested_at") <= instant
        and _utc(item.evaluated_at, "evaluated_at") <= instant
    ]
    groups: dict[tuple[str, str, str, str], dict[datetime, set[str]]] = {}
    for item in visible:
        key = (item.exchange_id, item.market_id, item.base_asset_id, item.quote_asset_id)
        source_instant = _utc(item.source_ts, "source_ts")
        groups.setdefault(key, {}).setdefault(source_instant, set()).add(item.listing_status)
    # Different states at different source times are lifecycle observations,
    # not contradictions. Conflict only when the same source instant disagrees.
    conflicts = tuple(sorted(
        key for key, versions in groups.items()
        if any(len(statuses) > 1 for statuses in versions.values())
    ))
    visible.sort(key=lambda item: (
        item.exchange_id, item.market_id, item.first_seen_at, item.observation_id
    ))
    return ListingSnapshot(
        instant, tuple(visible), conflicts, tuple(sorted(duplicates)),
        ("point_in_time_observations_only", "no_token_legitimacy_or_trade_intent_inference",
         "no_unconfigured_provider_or_exchange_coverage_claim"),
    )
