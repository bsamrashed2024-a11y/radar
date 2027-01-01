"""Bounded read-only opportunity scanner over Unit 11/12 contracts.

The scanner orchestrates already-computed evidence. It does not poll providers,
rank assets, invent signals, or convert research states into trading advice.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json

from radar.analytics.owner_school import OwnerSchoolResult
from radar.analytics.strategies import (
    StrategyConditionEvidence, StrategyEvaluation, evaluate_strategy,
)

MAX_SCAN_TARGETS = 500


class ScannerContractError(ValueError):
    """Raised when scan requests violate bounded, deterministic contracts."""


@dataclass(frozen=True, slots=True)
class ScanTarget:
    market_id: str
    strategy_id: str
    school: OwnerSchoolResult
    conditions: tuple[StrategyConditionEvidence, ...]


@dataclass(frozen=True, slots=True)
class ScanResult:
    scan_id: str
    as_of: datetime
    status: str
    target_count: int
    evaluations: tuple[StrategyEvaluation, ...]
    state_counts: tuple[tuple[str, int], ...]
    eligible_count: int
    limitations: tuple[str, ...]


def scan_opportunities(
    targets: tuple[ScanTarget, ...] | list[ScanTarget],
    *,
    as_of: datetime,
    max_targets: int = MAX_SCAN_TARGETS,
) -> ScanResult:
    """Evaluate a bounded batch, preserving all states and deterministic order."""
    if not isinstance(targets, (tuple, list)):
        raise ScannerContractError("scan_targets_invalid")
    if isinstance(max_targets, bool) or not isinstance(max_targets, int) or not 1 <= max_targets <= MAX_SCAN_TARGETS:
        raise ScannerContractError("scan_limit_invalid")
    if len(targets) > max_targets:
        raise ScannerContractError("scan_target_limit_exceeded")
    if not isinstance(as_of, datetime) or as_of.tzinfo is None or as_of.utcoffset() is None:
        raise ScannerContractError("scan_as_of_must_be_timezone_aware")
    instant = as_of.astimezone(timezone.utc)

    identities: set[tuple[str, str]] = set()
    ordered: list[ScanTarget] = []
    for target in targets:
        if not isinstance(target, ScanTarget):
            raise ScannerContractError("scan_target_item_invalid")
        if not isinstance(target.market_id, str) or not target.market_id.strip():
            raise ScannerContractError("scan_market_id_invalid")
        if not isinstance(target.strategy_id, str) or not target.strategy_id.strip():
            raise ScannerContractError("scan_strategy_id_invalid")
        if not isinstance(target.school, OwnerSchoolResult):
            raise ScannerContractError("scan_owner_school_result_required")
        if target.school.market_id != target.market_id:
            raise ScannerContractError("scan_school_market_mismatch")
        identity = (target.market_id, target.strategy_id)
        if identity in identities:
            raise ScannerContractError("scan_target_duplicate")
        identities.add(identity)
        ordered.append(target)

    ordered.sort(key=lambda item: (item.market_id, item.strategy_id))
    evaluations = tuple(
        evaluate_strategy(
            target.strategy_id, target.school, target.conditions, as_of=instant
        )
        for target in ordered
    )
    counts: dict[str, int] = {}
    for result in evaluations:
        counts[result.state] = counts.get(result.state, 0) + 1
    # No READY state can currently be emitted by Unit 12 because the owner risk
    # policy verifier is not integrated; retain this count for the future gate.
    eligible = sum(1 for result in evaluations if result.state == "READY")
    digest_payload = {
        "as_of": instant.isoformat(),
        "targets": [
            {
                "market_id": target.market_id,
                "strategy_id": target.strategy_id,
                "school_version": target.school.version,
                "school_status": target.school.status,
                "school_as_of": target.school.as_of.isoformat(),
                "evidence_ids": list(target.school.evidence_ids),
                "source_ids": list(target.school.source_ids),
                "conditions": [
                    {
                        "condition_id": item.condition_id,
                        "state": item.state,
                        "evidence_ids": list(item.evidence_ids),
                        "source_ids": list(item.source_ids),
                        "observed_at": item.observed_at.isoformat(),
                        "max_age_seconds": item.max_age_seconds,
                    }
                    for item in sorted(target.conditions, key=lambda value: value.condition_id)
                ],
            }
            for target in ordered
        ],
    }
    scan_id = "scan:" + sha256(
        json.dumps(digest_payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    limitations = (
        "read_only_no_provider_polling",
        "no_ranking_or_probability",
        "no_order_execution",
        "owner_approved_risk_policy_not_integrated",
    )
    status = "EMPTY" if not evaluations else "COMPLETED_WITH_BLOCKED_OR_NO_SETUP"
    return ScanResult(
        scan_id, instant, status, len(ordered), evaluations,
        tuple(sorted(counts.items())), eligible, limitations,
    )
