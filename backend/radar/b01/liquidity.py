"""Fail-closed order-book validation and sequence-aware synchronization primitives.

No venue sequence/checksum semantics are assumed. Production use requires an
explicit venue profile supplying all reconciliation functions.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import Callable, Iterable

from radar.b01.decimal_utils import decimal_value


class BookIntegrity(str, Enum):
    SYNCING = "SYNCING"
    SYNCED = "SYNCED"
    GAP_DETECTED = "GAP_DETECTED"
    STALE = "STALE"
    LEGACY_UNVERIFIED = "LEGACY_UNVERIFIED"
    UNVERIFIED = "UNVERIFIED"


class BookValidationError(ValueError):
    pass


@dataclass(frozen=True)
class Level:
    price: Decimal
    quantity: Decimal

    @classmethod
    def parse(cls, price, quantity) -> "Level":
        return cls(decimal_value(price, positive=True),
                   decimal_value(quantity, positive=True))


@dataclass(frozen=True)
class NormalizedBook:
    bids: tuple[Level, ...]
    asks: tuple[Level, ...]
    best_bid: Decimal
    best_ask: Decimal


def normalize_book(bids: Iterable[tuple[object, object]],
                   asks: Iterable[tuple[object, object]]) -> NormalizedBook:
    bid_levels = tuple(Level.parse(p, q) for p, q in bids)
    ask_levels = tuple(Level.parse(p, q) for p, q in asks)
    if not bid_levels or not ask_levels:
        raise BookValidationError("empty_side")
    for side, levels, descending in (("bids", bid_levels, True),
                                     ("asks", ask_levels, False)):
        prices = [level.price for level in levels]
        if len(prices) != len(set(prices)):
            raise BookValidationError(f"duplicate_price_level:{side}")
        expected = sorted(prices, reverse=descending)
        if prices != expected:
            raise BookValidationError(f"invalid_price_order:{side}")
    best_bid, best_ask = bid_levels[0].price, ask_levels[0].price
    if best_bid >= best_ask:
        raise BookValidationError("crossed_or_locked_book")
    return NormalizedBook(bid_levels, ask_levels, best_bid, best_ask)


def slippage_bps(levels: Iterable[Level], notional: str | Decimal, *,
                 side: str) -> Decimal | None:
    """Return execution-price impact in bps for quote-currency notional.

    BUY consumes asks; SELL consumes bids. None means the requested notional
    exceeds supplied depth. The caller must pass levels in best-price order.
    """
    target = decimal_value(notional, positive=True)
    if side not in {"BUY", "SELL"}:
        raise ValueError("side_must_be_BUY_or_SELL")
    book_levels = tuple(levels)
    if not book_levels:
        return None
    remaining = target
    filled_base = Decimal(0)
    quote_total = Decimal(0)
    for level in book_levels:
        quote_capacity = level.price * level.quantity
        take_quote = min(remaining, quote_capacity)
        if take_quote > 0:
            filled_base += take_quote / level.price
            quote_total += take_quote
            remaining -= take_quote
        if remaining == 0:
            break
    if remaining > 0 or filled_base == 0:
        return None
    vwap = quote_total / filled_base
    reference = book_levels[0].price
    impact = (vwap / reference - 1) if side == "BUY" else (1 - vwap / reference)
    return impact * Decimal(10000)


@dataclass(frozen=True)
class VenueBookProfile:
    profile_version: str
    is_next_sequence: Callable[[str, str], bool]
    snapshot_covers_first_diff: Callable[[str, str], bool]
    checksum_valid: Callable[[NormalizedBook, str | None], bool | None]
    apply_diff: Callable[[NormalizedBook, object, object], tuple[Iterable, Iterable]] | None = None

    def __post_init__(self):
        if not self.profile_version or not callable(self.is_next_sequence) or not callable(self.snapshot_covers_first_diff) or not callable(self.checksum_valid):
            raise ValueError("complete_venue_profile_required")


@dataclass
class BookSession:
    market_id: str
    source_id: str
    connection_epoch: str
    profile: VenueBookProfile | None = None
    integrity: BookIntegrity = BookIntegrity.SYNCING
    last_sequence: str | None = None
    book: NormalizedBook | None = None
    reason: str | None = "initial_snapshot_required"
    checksum_status: str = "UNVERIFIED"

    def accept_snapshot(self, sequence: str, bids, asks, *, checksum: str | None = None) -> None:
        # A replacement snapshot supersedes the old state only after every
        # validation succeeds; never leave an earlier book readable on failure.
        self.integrity, self.reason = BookIntegrity.SYNCING, "snapshot_validation_in_progress"
        self.book, self.last_sequence = None, None
        self.checksum_status = "UNVERIFIED"
        if self.profile is None:
            self.integrity, self.reason = BookIntegrity.UNVERIFIED, "PROFILE_REQUIRED"
            raise BookValidationError("PROFILE_REQUIRED")
        if sequence is None or not str(sequence).strip():
            self.integrity, self.reason = BookIntegrity.GAP_DETECTED, "snapshot_sequence_required"
            raise BookValidationError("snapshot_sequence_required")
        try:
            candidate = normalize_book(bids, asks)
            check = self.profile.checksum_valid(candidate, checksum)
        except Exception as exc:
            self.integrity, self.reason = BookIntegrity.GAP_DETECTED, "snapshot_rejected"
            raise BookValidationError("snapshot_rejected") from exc
        if check is False:
            self.integrity, self.reason = BookIntegrity.GAP_DETECTED, "checksum_mismatch"
            self.checksum_status = "MISMATCH"
            raise BookValidationError("checksum_mismatch")
        if check is not True and check is not None:
            self.integrity, self.reason = BookIntegrity.UNVERIFIED, "invalid_checksum_verdict"
            raise BookValidationError("invalid_checksum_verdict")
        self.checksum_status = "VERIFIED" if check is True else "UNSUPPORTED"
        self.book, self.last_sequence = candidate, str(sequence)
        self.integrity, self.reason = BookIntegrity.SYNCED, None

    def apply_diff(self, sequence: str, bids, asks, *, checksum: str | None = None) -> None:
        if self.profile is None:
            self.integrity, self.reason = BookIntegrity.UNVERIFIED, "PROFILE_REQUIRED"
            raise BookValidationError("PROFILE_REQUIRED")
        if self.integrity is not BookIntegrity.SYNCED or self.last_sequence is None or self.book is None:
            raise BookValidationError("initial_snapshot_required")
        if not self.profile.is_next_sequence(self.last_sequence, str(sequence)):
            self.integrity, self.reason = BookIntegrity.GAP_DETECTED, "sequence_gap"
            self.book = None
            raise BookValidationError("sequence_gap")
        if self.profile.apply_diff is None:
            self.integrity, self.reason = BookIntegrity.UNVERIFIED, "venue_diff_mutator_required"
            self.book = None
            raise BookValidationError("venue_diff_mutator_required")
        try:
            next_bids, next_asks = self.profile.apply_diff(self.book, bids, asks)
            candidate = normalize_book(next_bids, next_asks)
        except Exception:
            self.integrity, self.reason = BookIntegrity.GAP_DETECTED, "diff_rejected"
            self.book = None
            raise
        try:
            check = self.profile.checksum_valid(candidate, checksum)
        except Exception as exc:
            self.integrity, self.reason = BookIntegrity.UNVERIFIED, "checksum_validation_failed"
            self.book = None
            raise BookValidationError("checksum_validation_failed") from exc
        if check is False:
            self.integrity, self.reason = BookIntegrity.GAP_DETECTED, "checksum_mismatch"
            self.checksum_status = "MISMATCH"
            self.book = None
            raise BookValidationError("checksum_mismatch")
        if check is not True and check is not None:
            self.integrity, self.reason = BookIntegrity.UNVERIFIED, "invalid_checksum_verdict"
            self.book = None
            raise BookValidationError("invalid_checksum_verdict")
        self.checksum_status = "VERIFIED" if check is True else "UNSUPPORTED"
        self.book, self.last_sequence = candidate, str(sequence)
        self.integrity, self.reason = BookIntegrity.SYNCED, None

    def reconnect(self, new_epoch: str) -> None:
        if not new_epoch or new_epoch == self.connection_epoch:
            raise ValueError("new_connection_epoch_required")
        self.connection_epoch = new_epoch
        self.last_sequence = None
        self.book = None
        self.integrity, self.reason = BookIntegrity.SYNCING, "new_epoch_requires_snapshot"


def reconcile_snapshot_and_diffs(profile: VenueBookProfile | None, snapshot_sequence: str,
                                  snapshot_bids, snapshot_asks,
                                  diffs: Iterable[tuple[str, object, object, str]], *,
                                  checksum: str | None) -> tuple[NormalizedBook, str]:
    """Reconcile a snapshot with a buffered contiguous diff chain.

    Each buffered diff is (sequence, bid_delta, ask_delta, checksum). The
    profile supplies the venue-specific boundary, sequence and mutation rules.
    No candidate is returned unless every step validates.
    """
    if profile is None:
        raise BookValidationError("PROFILE_REQUIRED")
    if profile.apply_diff is None:
        raise BookValidationError("venue_diff_mutator_required")
    candidate = normalize_book(snapshot_bids, snapshot_asks)
    try:
        snapshot_check = profile.checksum_valid(candidate, checksum)
    except Exception as exc:
        raise BookValidationError("checksum_validation_failed") from exc
    if snapshot_check is False:
        raise BookValidationError("checksum_mismatch")
    if snapshot_check is not True and snapshot_check is not None:
        raise BookValidationError("invalid_checksum_verdict")
    pending = list(diffs)
    if pending and not profile.snapshot_covers_first_diff(snapshot_sequence, str(pending[0][0])):
        raise BookValidationError("snapshot_diff_boundary_mismatch")
    last_sequence = str(snapshot_sequence)
    for index, (sequence, bid_delta, ask_delta, diff_checksum) in enumerate(pending):
        sequence = str(sequence)
        if index > 0 and not profile.is_next_sequence(last_sequence, sequence):
            raise BookValidationError("sequence_gap")
        try:
            next_bids, next_asks = profile.apply_diff(candidate, bid_delta, ask_delta)
            candidate = normalize_book(next_bids, next_asks)
        except Exception as exc:
            raise BookValidationError("diff_rejected") from exc
        try:
            diff_check = profile.checksum_valid(candidate, diff_checksum)
        except Exception as exc:
            raise BookValidationError("checksum_validation_failed") from exc
        if diff_check is False:
            raise BookValidationError("checksum_mismatch")
        if diff_check is not True and diff_check is not None:
            raise BookValidationError("invalid_checksum_verdict")
        last_sequence = sequence
    return candidate, last_sequence
