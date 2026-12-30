"""Provider-neutral, raw-only on-chain identity and replay contracts.

This module performs no I/O and makes no chain/provider capability claims.
Chain-specific event locators are supplied by an adapter; this module never
guesses EVM log indexes, UTXO output indexes, or account-chain instruction paths.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from enum import Enum
import hashlib
import json
import re


class FinalityState(str, Enum):
    PENDING_FINALITY = "PENDING_FINALITY"
    FINALIZED = "FINALIZED"
    REORGED_OR_ORPHANED = "REORGED_OR_ORPHANED"


class ReplayDisposition(str, Enum):
    NEW = "NEW"
    DUPLICATE = "DUPLICATE"
    CONFLICT = "CONFLICT"


def _required_text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip() or value != value.strip() or "\x00" in value:
        raise ValueError(f"invalid_{field}")
    return value


@dataclass(frozen=True, slots=True)
class ObservationIdentity:
    """Stable event identity scoped to a canonical chain/network.

    block_hash is deliberately not part of identity: a reorg/correction is a
    new append-only observation revision for the same transaction event.
    event_locator is opaque and must be canonicalized by the chain adapter.
    """

    chain_id: str
    transaction_hash: str
    event_locator: str

    def __post_init__(self) -> None:
        _required_text(self.chain_id, "chain_id")
        _required_text(self.transaction_hash, "transaction_hash")
        _required_text(self.event_locator, "event_locator")

    def canonical_key(self) -> str:
        return json.dumps(
            [self.chain_id, self.transaction_hash, self.event_locator],
            ensure_ascii=False,
            separators=(",", ":"),
        )

    @property
    def observation_id(self) -> str:
        return hashlib.sha256(self.canonical_key().encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class RawTransferObservation:
    """Minimal raw transfer observation; intentionally excludes attribution/USD."""

    identity: ObservationIdentity
    block_number: int
    block_hash: str
    asset_id: str
    amount_native: str
    source_id: str
    finality: FinalityState

    def __post_init__(self) -> None:
        if not isinstance(self.identity, ObservationIdentity):
            raise ValueError("invalid_observation_identity")
        if isinstance(self.block_number, bool) or not isinstance(self.block_number, int) or self.block_number < 0:
            raise ValueError("invalid_block_number")
        _required_text(self.block_hash, "block_hash")
        _required_text(self.asset_id, "asset_id")
        _required_text(self.source_id, "source_id")
        if not isinstance(self.finality, FinalityState):
            raise ValueError("invalid_finality_state")
        if (not isinstance(self.amount_native, str) or not self.amount_native.strip()
                or self.amount_native != self.amount_native.strip()):
            raise ValueError("native_amount_must_be_decimal_string")
        try:
            amount = Decimal(self.amount_native)
        except InvalidOperation as exc:
            raise ValueError("invalid_native_amount") from exc
        if not amount.is_finite() or amount < 0:
            raise ValueError("invalid_native_amount")

    def canonical_payload(self) -> dict[str, object]:
        return {
            "identity": self.identity.canonical_key(),
            "block_number": self.block_number,
            "block_hash": self.block_hash,
            "asset_id": self.asset_id,
            "amount_native": self.amount_native,
            "source_id": self.source_id,
            "finality": self.finality.value,
        }

    @property
    def fingerprint(self) -> str:
        encoded = json.dumps(
            self.canonical_payload(),
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def classify_replay(
    existing_fingerprint: str | None,
    incoming: RawTransferObservation,
) -> ReplayDisposition:
    """Classify an idempotent replay without overwriting conflicting history."""
    if existing_fingerprint is None:
        return ReplayDisposition.NEW
    if not isinstance(existing_fingerprint, str) or not re.fullmatch(r"[0-9a-f]{64}", existing_fingerprint):
        raise ValueError("invalid_existing_fingerprint")
    if existing_fingerprint == incoming.fingerprint:
        return ReplayDisposition.DUPLICATE
    return ReplayDisposition.CONFLICT
