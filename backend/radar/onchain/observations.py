"""Canonical, immutable on-chain observations with point-in-time lineage.

This module deliberately does not infer wallet identity or buy/sell intent.
Raw token quantities remain integers; normalized amounts use Decimal only
when token decimals are explicitly supplied and validated.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from enum import StrEnum
import hashlib
import json
import re


_HASH_32 = re.compile(r"^0x[0-9a-fA-F]{64}$")
_PAYLOAD_HASH = re.compile(r"^[0-9a-fA-F]{64}$")


class ObservationValidationError(ValueError):
    """Raised when an on-chain observation violates the canonical contract."""


class EventType(StrEnum):
    TRANSFER = "TRANSFER"
    MINT = "MINT"
    BURN = "BURN"
    SWAP = "SWAP"
    BRIDGE = "BRIDGE"
    STAKING = "STAKING"
    UNLOCK = "UNLOCK"
    EXCHANGE_FLOW = "EXCHANGE_FLOW"
    PROTOCOL = "PROTOCOL"
    UNCLASSIFIED = "UNCLASSIFIED"


class DataState(StrEnum):
    MOCK = "MOCK"
    TEST_FIXTURE = "TEST_FIXTURE"
    ADAPTER_REQUIRED = "ADAPTER_REQUIRED"
    LIVE = "LIVE"
    DELAYED = "DELAYED"
    PARTIAL = "PARTIAL"
    UNAVAILABLE = "UNAVAILABLE"
    ERROR = "ERROR"
    STALE = "STALE"


class FinalityState(StrEnum):
    UNKNOWN = "UNKNOWN"
    PROVISIONAL = "PROVISIONAL"
    CONFIRMED = "CONFIRMED"
    FINALIZED = "FINALIZED"
    ORPHANED = "ORPHANED"


def _utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ObservationValidationError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


def _required_text(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ObservationValidationError(f"{field}_required")
    return value.strip()


@dataclass(frozen=True, slots=True)
class OnchainObservation:
    chain_id: str
    block_height: int
    block_hash: str
    transaction_hash: str
    transaction_index: int
    event_index: int
    asset_id: str
    token_standard: str
    token_decimals: int
    raw_amount: int
    sender_address: str | None
    recipient_address: str | None
    event_type: EventType
    block_time: datetime
    first_seen_at: datetime
    received_at: datetime
    ingested_at: datetime
    evaluated_at: datetime
    source_id: str
    adapter_version: str
    source_reference: str
    payload_sha256: str
    finality: FinalityState = FinalityState.UNKNOWN
    data_state: DataState = DataState.ADAPTER_REQUIRED
    origin: str = "ADAPTER_REQUIRED"
    completeness: str = "UNKNOWN"
    freshness: str = "UNKNOWN"
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for field in ("chain_id", "asset_id", "token_standard", "source_id",
                      "adapter_version", "source_reference"):
            object.__setattr__(self, field, _required_text(getattr(self, field), field))

        for field in ("block_height", "transaction_index", "event_index", "token_decimals", "raw_amount"):
            value = getattr(self, field)
            if isinstance(value, bool) or not isinstance(value, int):
                raise ObservationValidationError(f"{field}_must_be_integer")
        if self.block_height < 0 or self.transaction_index < 0 or self.event_index < 0:
            raise ObservationValidationError("block_or_event_position_negative")
        if not 0 <= self.token_decimals <= 36:
            raise ObservationValidationError("token_decimals_out_of_bounds")
        if self.raw_amount < 0:
            raise ObservationValidationError("raw_amount_negative")

        if not _HASH_32.fullmatch(self.block_hash or ""):
            raise ObservationValidationError("block_hash_invalid")
        if not _HASH_32.fullmatch(self.transaction_hash or ""):
            raise ObservationValidationError("transaction_hash_invalid")
        if not _PAYLOAD_HASH.fullmatch(self.payload_sha256 or ""):
            raise ObservationValidationError("payload_sha256_invalid")

        if not isinstance(self.event_type, EventType):
            raise ObservationValidationError("event_type_invalid")
        if not isinstance(self.finality, FinalityState):
            raise ObservationValidationError("finality_state_invalid")
        if not isinstance(self.data_state, DataState):
            raise ObservationValidationError("data_state_invalid")
        if self.origin not in {"LIVE", "DELAYED", "PARTIAL", "MOCK", "TEST_FIXTURE",
                               "ADAPTER_REQUIRED", "UNAVAILABLE", "ERROR"}:
            raise ObservationValidationError("origin_invalid")
        if self.completeness not in {"COMPLETE", "PARTIAL", "UNKNOWN"}:
            raise ObservationValidationError("completeness_invalid")
        if self.freshness not in {"FRESH", "STALE", "UNKNOWN"}:
            raise ObservationValidationError("freshness_invalid")
        if self.data_state in {DataState.MOCK, DataState.TEST_FIXTURE} and self.origin not in {"MOCK", "TEST_FIXTURE"}:
            raise ObservationValidationError("fixture_origin_state_mismatch")
        if self.origin in {"MOCK", "TEST_FIXTURE"} and self.data_state not in {DataState.MOCK, DataState.TEST_FIXTURE}:
            raise ObservationValidationError("fixture_state_origin_mismatch")
        if self.data_state == DataState.ADAPTER_REQUIRED and self.origin == "LIVE":
            raise ObservationValidationError("adapter_required_cannot_be_live")

        if self.sender_address is not None:
            object.__setattr__(self, "sender_address", _required_text(self.sender_address, "sender_address"))
        if self.recipient_address is not None:
            object.__setattr__(self, "recipient_address", _required_text(self.recipient_address, "recipient_address"))
        if not isinstance(self.limitations, tuple) or any(
            not isinstance(item, str) or not item.strip() for item in self.limitations
        ):
            raise ObservationValidationError("limitations_invalid")

        stamps = []
        for field in ("block_time", "first_seen_at", "received_at", "ingested_at", "evaluated_at"):
            stamp = _utc(getattr(self, field), field)
            object.__setattr__(self, field, stamp)
            stamps.append(stamp)
        if stamps != sorted(stamps):
            raise ObservationValidationError("observation_timestamps_not_monotonic")
        if self.finality == FinalityState.ORPHANED and self.data_state == DataState.LIVE:
            # A previously-live observation can become orphaned; it must not be
            # rewritten as valid LIVE evidence after the reorg.
            object.__setattr__(self, "freshness", "STALE")

    @property
    def normalized_amount(self) -> Decimal:
        """Exact token amount; no float conversion or USD valuation."""
        return Decimal(self.raw_amount).scaleb(-self.token_decimals)

    @property
    def idempotency_key(self) -> str:
        """Stable chain-scoped identity for deterministic provider replay."""
        return f"{self.chain_id}:{self.transaction_hash.lower()}:{self.event_index}:{self.asset_id}"

    @property
    def observation_id(self) -> str:
        identity = {
            "chain_id": self.chain_id,
            "transaction_hash": self.transaction_hash.lower(),
            "event_index": self.event_index,
            "asset_id": self.asset_id,
        }
        encoded = json.dumps(identity, sort_keys=True, separators=(",", ":")).encode()
        return hashlib.sha256(encoded).hexdigest()

    def available_as_of(self, as_of: datetime) -> bool:
        """Whether this record had been ingested by a historical evaluation time."""
        instant = _utc(as_of, "as_of")
        return self.first_seen_at <= instant and self.ingested_at <= instant

    def as_dict(self) -> dict[str, object]:
        return {
            "observation_id": self.observation_id,
            "idempotency_key": self.idempotency_key,
            "chain_id": self.chain_id,
            "block_height": self.block_height,
            "block_hash": self.block_hash.lower(),
            "transaction_hash": self.transaction_hash.lower(),
            "transaction_index": self.transaction_index,
            "event_index": self.event_index,
            "asset_id": self.asset_id,
            "token_standard": self.token_standard,
            "token_decimals": self.token_decimals,
            "raw_amount": str(self.raw_amount),
            "normalized_amount": format(self.normalized_amount, "f"),
            "sender_address": self.sender_address,
            "recipient_address": self.recipient_address,
            "event_type": self.event_type.value,
            "block_time": self.block_time.isoformat(),
            "first_seen_at": self.first_seen_at.isoformat(),
            "received_at": self.received_at.isoformat(),
            "ingested_at": self.ingested_at.isoformat(),
            "evaluated_at": self.evaluated_at.isoformat(),
            "source_id": self.source_id,
            "adapter_version": self.adapter_version,
            "source_reference": self.source_reference,
            "payload_sha256": self.payload_sha256.lower(),
            "finality": self.finality.value,
            "data_state": self.data_state.value,
            "origin": self.origin,
            "completeness": self.completeness,
            "freshness": self.freshness,
            "limitations": list(self.limitations),
            "interpretation": "UNCLASSIFIED_TRANSFER_EVIDENCE",
            "wallet_identity_inferred": False,
            "buy_sell_intent_inferred": False,
            "usd_value": None,
        }
