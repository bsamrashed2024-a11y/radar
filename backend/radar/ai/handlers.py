"""Concrete, fail-closed Unit22 read adapter for B01 market observations.

The adapter is read-only and requires an explicitly supplied B01ReadService.
It does not fetch providers or infer freshness/production eligibility.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from radar.ai.context import RadarAIContextError, ReadOnlyToolRegistry
from radar.b01.read_service import B01ReadRejected, B01ReadService


def register_b01_market_snapshot_handler(
    registry: ReadOnlyToolRegistry, service: B01ReadService
) -> None:
    """Register the B01 latest spot order-book reader as market.snapshot.read."""
    if not isinstance(registry, ReadOnlyToolRegistry):
        raise RadarAIContextError("read_tool_registry_invalid")
    if not isinstance(service, B01ReadService):
        raise RadarAIContextError("b01_read_service_required")

    def read_market_snapshot(arguments: dict[str, Any]) -> dict[str, Any]:
        if set(arguments) != {"market_id", "source_id"}:
            raise RadarAIContextError("market_snapshot_arguments_invalid")
        market_id, source_id = arguments["market_id"], arguments["source_id"]
        if any(not isinstance(value, str) or not value.strip()
               for value in (market_id, source_id)):
            raise RadarAIContextError("market_snapshot_identity_invalid")
        try:
            record = service.latest_orderbook(
                market_id=market_id.strip(), source_id=source_id.strip()
            )
        except B01ReadRejected as exc:
            raise RadarAIContextError(f"market_snapshot_read_rejected:{exc}") from None
        if record is None:
            return {
                "status": "UNAVAILABLE",
                "market_id": market_id.strip(),
                "source_id": source_id.strip(),
                "reason": "no_persisted_orderbook_observation",
                "freshness": "UNASSESSED",
                "production_eligible": False,
            }
        # Explicitly project fields; do not expose arbitrary DB columns.
        eligible = record.get("integrity_eligible") is True
        return {
            "status": (
                "INTEGRITY_VERIFIED_FRESHNESS_UNASSESSED"
                if eligible else "INTEGRITY_NOT_VERIFIED"
            ),
            "market_id": market_id.strip(),
            "source_id": source_id.strip(),
            "observation_id": record.get("observation_id"),
            "as_of": record.get("as_of"),
            "origin": record.get("origin"),
            "data_state": record.get("data_state"),
            "integrity_status": record.get("integrity_status"),
            "connection_health": record.get("connection_health"),
            "checksum_status": record.get("checksum_status"),
            "freshness": "UNASSESSED",
            "production_eligible": False,
            "levels_integrity_eligible": record.get("levels_integrity_eligible") is True,
            "levels": record.get("levels", []) if eligible else [],
            "read_contract_version": record.get("read_contract_version"),
            "limitations": [
                "freshness_not_assessed",
                "production_eligibility_not_granted",
                "point_in_time_persisted_observation_only",
            ],
        }

    registry.register(
        "market.snapshot.read", read_market_snapshot, read_only=True
    )


def register_source_status_handler(registry: ReadOnlyToolRegistry, repository: Any) -> None:
    """Register a bounded read-only view of persisted source health.

    The legacy source_status row is operational telemetry, not a capability
    certification. The response therefore never maps status='ok' to LIVE or
    SUPPORTED and never exposes raw last_error text.
    """
    from radar.quality.repositories.source_status_repo import SourceStatusRepo

    if not isinstance(registry, ReadOnlyToolRegistry):
        raise RadarAIContextError("read_tool_registry_invalid")
    if not isinstance(repository, SourceStatusRepo):
        raise RadarAIContextError("source_status_repository_required")

    def read_source_status(arguments: dict[str, Any]) -> dict[str, Any]:
        if set(arguments) != {"source_id"}:
            raise RadarAIContextError("source_status_arguments_invalid")
        source_id = arguments["source_id"]
        if not isinstance(source_id, str) or not source_id.strip():
            raise RadarAIContextError("source_status_identity_invalid")
        source_id = source_id.strip()
        row = repository.get(source_id)
        if row is None:
            return {
                "status": "UNAVAILABLE",
                "source_id": source_id,
                "reason": "no_persisted_source_status",
                "capability_status": "NOT_ASSESSED",
                "freshness": "UNASSESSED",
                "production_eligible": False,
            }
        # Only project known, non-sensitive telemetry fields. In particular,
        # do not return last_error, arbitrary row columns, or infer capability.
        return {
            "status": str(row["status"]),
            "source_id": source_id,
            "last_success_at": row["last_success_at"],
            "last_error_at": row["last_error_at"],
            "latency_ms": row["latency_ms"],
            "updated_at": row["updated_at"],
            "capability_status": "NOT_ASSESSED",
            "freshness": "UNASSESSED",
            "production_eligible": False,
            "limitations": [
                "legacy_operational_status_only",
                "capability_not_assessed",
                "freshness_not_assessed",
                "raw_error_details_withheld",
            ],
        }

    registry.register("source.status.read", read_source_status, read_only=True)


def register_alert_history_handler(registry: ReadOnlyToolRegistry, service: Any) -> None:
    """Register a bounded read-only reader for persisted Unit 23 alert history.

    The handler requires an explicit AlertHistoryReadService and returns a
    deliberately small projection. It never reports delivery as completed.
    """
    from datetime import datetime
    from radar.alerts.read_service import AlertHistoryReadService

    if not isinstance(registry, ReadOnlyToolRegistry):
        raise RadarAIContextError("read_tool_registry_invalid")
    if not isinstance(service, AlertHistoryReadService):
        raise RadarAIContextError("alert_history_read_service_required")

    def read_alert_history(arguments: dict[str, Any]) -> dict[str, Any]:
        allowed = {"as_of", "instrument_id", "include_suppressed"}
        if not {"as_of"} <= set(arguments) or set(arguments) - allowed:
            raise RadarAIContextError("alert_history_arguments_invalid")
        raw_as_of = arguments["as_of"]
        if not isinstance(raw_as_of, str) or not raw_as_of.strip():
            raise RadarAIContextError("alert_history_as_of_invalid")
        try:
            instant = datetime.fromisoformat(raw_as_of.strip().replace("Z", "+00:00"))
        except ValueError:
            raise RadarAIContextError("alert_history_as_of_invalid") from None
        if instant.tzinfo is None or instant.utcoffset() is None:
            raise RadarAIContextError("alert_history_as_of_must_be_timezone_aware")
        instrument_id = arguments.get("instrument_id")
        if instrument_id is not None and (
            not isinstance(instrument_id, str) or not instrument_id.strip()
        ):
            raise RadarAIContextError("alert_history_instrument_id_invalid")
        include_suppressed = arguments.get("include_suppressed", False)
        if not isinstance(include_suppressed, bool):
            raise RadarAIContextError("alert_history_include_suppressed_invalid")
        try:
            rows = service.list_decisions(
                as_of=instant,
                instrument_id=instrument_id.strip() if instrument_id else None,
                include_suppressed=include_suppressed,
            )
        except (ValueError, TypeError) as exc:
            raise RadarAIContextError(f"alert_history_read_rejected:{exc}") from None
        projected = []
        for row in rows:
            projected.append({
                "idempotency_key": row["idempotency_key"],
                "alert_type": row["alert_type"],
                "instrument_id": row["instrument_id"],
                "rule_id": row["rule_id"],
                "rule_version": row["rule_version"],
                "state": row["state"],
                "reasons": row["reasons"],
                "evidence_ids": row["evidence_ids"],
                "source_ids": row["source_ids"],
                "created_at": row["created_at"],
                "expires_at": row["expires_at"],
                "delivery_status": "NOT_ATTEMPTED",
            })
        return {
            "status": "AVAILABLE" if projected else "UNAVAILABLE",
            "as_of": instant.isoformat(),
            "records": projected,
            "record_count": len(projected),
            "delivery_claim": "NONE",
            "freshness": "AS_OF_QUERY_ONLY",
            "production_eligible": False,
            "limitations": [
                "persisted_alert_decisions_only",
                "no_notification_delivery_or_retry",
                "delivery_status_not_attempted",
                "as_of_query_does_not_prove_continuous_feed",
            ],
        }

    registry.register("alert.history.read", read_alert_history, read_only=True)



def register_indicator_snapshot_handler(
    registry: ReadOnlyToolRegistry, service: Any
) -> None:
    """Register a bounded as-of reader for persisted, provenance-aware Unit10 outputs."""
    from radar.ai.evidence_store import AIEvidenceReadService, AIEvidenceStoreError

    if not isinstance(registry, ReadOnlyToolRegistry):
        raise RadarAIContextError("read_tool_registry_invalid")
    if not isinstance(service, AIEvidenceReadService):
        raise RadarAIContextError("ai_evidence_read_service_required")

    def read_indicator_snapshots(arguments: dict[str, Any]) -> dict[str, Any]:
        allowed = {"market_id", "source_id", "timeframe", "as_of", "indicator_id", "limit"}
        required = {"market_id", "source_id", "timeframe", "as_of"}
        if not required <= set(arguments) or set(arguments) - allowed:
            raise RadarAIContextError("indicator_snapshot_arguments_invalid")
        raw_as_of = arguments["as_of"]
        if not isinstance(raw_as_of, str) or not raw_as_of.strip():
            raise RadarAIContextError("indicator_snapshot_as_of_invalid")
        try:
            instant = datetime.fromisoformat(raw_as_of.strip().replace("Z", "+00:00"))
        except ValueError:
            raise RadarAIContextError("indicator_snapshot_as_of_invalid") from None
        if instant.tzinfo is None or instant.utcoffset() is None:
            raise RadarAIContextError("indicator_snapshot_as_of_must_be_timezone_aware")
        try:
            records = service.list_indicators(
                market_id=arguments["market_id"],
                source_id=arguments["source_id"],
                timeframe=arguments["timeframe"],
                as_of=instant,
                indicator_id=arguments.get("indicator_id"),
                limit=arguments.get("limit", 50),
            )
        except (AIEvidenceStoreError, ValueError, TypeError) as exc:
            raise RadarAIContextError(f"indicator_snapshot_read_rejected:{exc}") from None
        return {
            "status": "AVAILABLE" if records else "UNAVAILABLE",
            "as_of": instant.isoformat(),
            "records": records,
            "record_count": len(records),
            "freshness": "AS_OF_QUERY_ONLY",
            "production_eligible": False,
            "limitations": [
                "persisted_indicator_snapshots_only",
                "legacy_indicator_values_not_used",
                "freshness_not_assessed",
                "continuous_feed_not_proven",
                "production_eligibility_not_granted",
            ],
        }

    registry.register("indicator.snapshot.read", read_indicator_snapshots, read_only=True)


def register_school_findings_handler(
    registry: ReadOnlyToolRegistry, service: Any
) -> None:
    """Register a bounded as-of reader for persisted Unit11 findings and evidence links."""
    from radar.ai.evidence_store import AIEvidenceReadService, AIEvidenceStoreError

    if not isinstance(registry, ReadOnlyToolRegistry):
        raise RadarAIContextError("read_tool_registry_invalid")
    if not isinstance(service, AIEvidenceReadService):
        raise RadarAIContextError("ai_evidence_read_service_required")

    def read_school_findings(arguments: dict[str, Any]) -> dict[str, Any]:
        allowed = {"market_id", "source_id", "timeframe", "as_of", "school_id", "limit"}
        required = {"market_id", "source_id", "timeframe", "as_of"}
        if not required <= set(arguments) or set(arguments) - allowed:
            raise RadarAIContextError("school_findings_arguments_invalid")
        raw_as_of = arguments["as_of"]
        if not isinstance(raw_as_of, str) or not raw_as_of.strip():
            raise RadarAIContextError("school_findings_as_of_invalid")
        try:
            instant = datetime.fromisoformat(raw_as_of.strip().replace("Z", "+00:00"))
        except ValueError:
            raise RadarAIContextError("school_findings_as_of_invalid") from None
        if instant.tzinfo is None or instant.utcoffset() is None:
            raise RadarAIContextError("school_findings_as_of_must_be_timezone_aware")
        try:
            records = service.list_school_findings(
                market_id=arguments["market_id"],
                source_id=arguments["source_id"],
                timeframe=arguments["timeframe"],
                as_of=instant,
                school_id=arguments.get("school_id"),
                limit=arguments.get("limit", 50),
            )
        except (AIEvidenceStoreError, ValueError, TypeError) as exc:
            raise RadarAIContextError(f"school_findings_read_rejected:{exc}") from None
        return {
            "status": "AVAILABLE" if records else "UNAVAILABLE",
            "as_of": instant.isoformat(),
            "records": records,
            "record_count": len(records),
            "freshness": "AS_OF_QUERY_ONLY",
            "production_eligible": False,
            "limitations": [
                "persisted_school_findings_only",
                "finding_evidence_links_are_explicit",
                "freshness_not_assessed",
                "continuous_feed_not_proven",
                "production_eligibility_not_granted",
            ],
        }

    registry.register("school.findings.read", read_school_findings, read_only=True)
