"""Leakage-resistant chronological dataset splitting for Unit 14.

This module prepares point-in-time train/validation/test slices only. It does
not simulate fills or report performance; those require accepted strategy and
owner-approved execution-cost contracts.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal


class BacktestSplitError(ValueError):
    """Raised when temporal split inputs are invalid or leakage-prone."""


@dataclass(frozen=True, slots=True)
class TemporalRecord:
    record_id: str
    market_id: str
    observed_at: datetime
    available_at: datetime
    evidence_ids: tuple[str, ...]
    source_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class WalkForwardWindow:
    window_id: str
    train_start: datetime
    train_end: datetime
    validation_start: datetime
    validation_end: datetime
    test_start: datetime
    test_end: datetime
    embargo_seconds: int


@dataclass(frozen=True, slots=True)
class BacktestPartition:
    name: Literal["TRAIN", "VALIDATION", "TEST"]
    start: datetime
    end: datetime
    record_ids: tuple[str, ...]
    evidence_ids: tuple[str, ...]
    source_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class WalkForwardSplit:
    window_id: str
    partitions: tuple[BacktestPartition, ...]
    excluded_record_ids: tuple[str, ...]
    exclusion_reasons: tuple[tuple[str, str], ...]
    limitations: tuple[str, ...]


def _utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise BacktestSplitError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


def split_walk_forward(
    records: tuple[TemporalRecord, ...] | list[TemporalRecord],
    window: WalkForwardWindow,
) -> WalkForwardSplit:
    """Create chronological partitions with availability-time and embargo guards."""
    if not isinstance(records, (tuple, list)):
        raise BacktestSplitError("records_collection_invalid")
    if not isinstance(window, WalkForwardWindow) or not window.window_id.strip():
        raise BacktestSplitError("walk_forward_window_invalid")
    if isinstance(window.embargo_seconds, bool) or not isinstance(window.embargo_seconds, int) or window.embargo_seconds < 0:
        raise BacktestSplitError("embargo_seconds_invalid")
    train_start = _utc(window.train_start, "train_start")
    train_end = _utc(window.train_end, "train_end")
    val_start = _utc(window.validation_start, "validation_start")
    val_end = _utc(window.validation_end, "validation_end")
    test_start = _utc(window.test_start, "test_start")
    test_end = _utc(window.test_end, "test_end")
    if not train_start < train_end < val_start < val_end < test_start < test_end:
        raise BacktestSplitError("walk_forward_boundaries_not_strictly_chronological")
    embargo = window.embargo_seconds
    if (val_start - train_end).total_seconds() < embargo or (test_start - val_end).total_seconds() < embargo:
        raise BacktestSplitError("walk_forward_embargo_not_satisfied")

    seen_records: set[str] = set()
    seen_evidence: set[str] = set()
    partitions: dict[str, list[TemporalRecord]] = {"TRAIN": [], "VALIDATION": [], "TEST": []}
    excluded: list[str] = []
    reasons: list[tuple[str, str]] = []
    ranges = (
        ("TRAIN", train_start, train_end),
        ("VALIDATION", val_start, val_end),
        ("TEST", test_start, test_end),
    )
    for record in records:
        if not isinstance(record, TemporalRecord):
            raise BacktestSplitError("temporal_record_invalid")
        if not isinstance(record.record_id, str) or not record.record_id.strip() or not isinstance(record.market_id, str) or not record.market_id.strip():
            raise BacktestSplitError("temporal_record_identity_invalid")
        if record.record_id in seen_records:
            raise BacktestSplitError("temporal_record_duplicate")
        seen_records.add(record.record_id)
        if not record.evidence_ids or not record.source_ids:
            raise BacktestSplitError("temporal_record_lineage_missing")
        if any(not isinstance(value, str) or not value.strip() for value in (*record.evidence_ids, *record.source_ids)):
            raise BacktestSplitError("temporal_record_lineage_invalid")
        if any(value in seen_evidence for value in record.evidence_ids):
            raise BacktestSplitError("temporal_evidence_reused_across_records")
        seen_evidence.update(record.evidence_ids)
        observed = _utc(record.observed_at, "observed_at")
        available = _utc(record.available_at, "available_at")
        if available < observed:
            raise BacktestSplitError("record_available_before_observed")
        assigned = False
        for name, start, end in ranges:
            if start <= observed < end:
                if available > end:
                    excluded.append(record.record_id)
                    reasons.append((record.record_id, "not_available_by_partition_end"))
                else:
                    partitions[name].append(record)
                assigned = True
                break
        if not assigned:
            excluded.append(record.record_id)
            reasons.append((record.record_id, "outside_selected_walk_forward_windows"))

    output: list[BacktestPartition] = []
    for name, start, end in ranges:
        items = sorted(partitions[name], key=lambda item: (item.observed_at, item.record_id))
        output.append(BacktestPartition(
            name, start, end,
            tuple(item.record_id for item in items),
            tuple(dict.fromkeys(evidence_id for item in items for evidence_id in item.evidence_ids)),
            tuple(dict.fromkeys(source_id for item in items for source_id in item.source_ids)),
        ))
    return WalkForwardSplit(
        window.window_id, tuple(output), tuple(excluded), tuple(reasons),
        ("chronological_no_shuffle", "availability_time_no_lookahead", "not_a_performance_backtest"),
    )
