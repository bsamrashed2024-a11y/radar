"""SQLite persistence for auditable Unit 23 alert decisions.

This store persists decisions only. It does not deliver notifications, mutate
delivery status, schedule retries, or manage user preferences.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone

from radar.alerts.candidates import AlertCandidate, AlertDecision, AlertState


def _utc_text(value: datetime, field: str) -> str:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def persist_alert_decision(
    conn: sqlite3.Connection,
    candidate: AlertCandidate,
    decision: AlertDecision,
) -> str:
    """Insert one immutable decision; repeated idempotency keys are UNCHANGED."""
    if not isinstance(candidate, AlertCandidate) or not isinstance(decision, AlertDecision):
        raise ValueError("alert_persistence_input_invalid")
    if decision.idempotency_key != candidate.idempotency_key:
        raise ValueError("alert_decision_candidate_key_mismatch")
    if decision.delivery_status != "NOT_ATTEMPTED":
        raise ValueError("alert_delivery_state_not_persistable")
    if decision.state not in {AlertState.CREATED, AlertState.SUPPRESSED}:
        raise ValueError("alert_decision_state_invalid")
    snapshot = {
        "alert_type": candidate.alert_type,
        "instrument_id": candidate.instrument_id,
        "rule_id": candidate.rule_id,
        "rule_version": candidate.rule_version,
        "evidence_ids": list(candidate.evidence_ids),
        "source_ids": list(candidate.source_ids),
        "event_window_id": candidate.event_window_id,
        "origin": candidate.origin,
        "data_state": candidate.data_state,
        "capability_status": candidate.capability_status,
        "freshness": candidate.freshness,
        "completeness": candidate.completeness,
        "units_verified": candidate.units_verified,
        "limitations": list(candidate.limitations),
    }
    existing = conn.execute(
        "SELECT candidate_snapshot_json,state,reasons_json FROM alert_records WHERE idempotency_key=?",
        (decision.idempotency_key,),
    ).fetchone()
    reasons_json = _json(list(decision.reasons))
    snapshot_json = _json(snapshot)
    if existing is not None:
        if tuple(existing) == (snapshot_json, decision.state.value, reasons_json):
            return "UNCHANGED"
        raise ValueError("alert_idempotency_key_payload_conflict")
    conn.execute(
        """INSERT INTO alert_records
           (idempotency_key,alert_type,instrument_id,rule_id,rule_version,event_window_id,
            state,reasons_json,evidence_ids_json,source_ids_json,candidate_snapshot_json,
            observed_at,received_at,created_at,expires_at,delivery_status)
           VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?, 'NOT_ATTEMPTED')""",
        (
            decision.idempotency_key, candidate.alert_type, candidate.instrument_id,
            candidate.rule_id, candidate.rule_version, candidate.event_window_id,
            decision.state.value, reasons_json, _json(list(decision.evidence_ids)),
            _json(list(decision.source_ids)), snapshot_json,
            _utc_text(candidate.observed_at, "observed_at"),
            _utc_text(candidate.received_at, "received_at"),
            _utc_text(candidate.created_at, "created_at"),
            _utc_text(candidate.expires_at, "expires_at"),
        ),
    )
    return "INSERTED"


def list_alert_decisions(
    conn: sqlite3.Connection,
    *,
    as_of: datetime,
    instrument_id: str | None = None,
    include_suppressed: bool = False,
) -> list[dict]:
    """Read unexpired decisions as-of a UTC instant; never expose expired records."""
    instant = _utc_text(as_of, "as_of")
    if instrument_id is not None and (not isinstance(instrument_id, str) or not instrument_id.strip()):
        raise ValueError("instrument_id_invalid")
    clauses = ["expires_at > ?"]
    params: list[str] = [instant]
    if not include_suppressed:
        clauses.append("state = 'CREATED'")
    if instrument_id is not None:
        clauses.append("instrument_id = ?")
        params.append(instrument_id.strip())
    rows = conn.execute(
        "SELECT * FROM alert_records WHERE " + " AND ".join(clauses) +
        " ORDER BY created_at,idempotency_key",
        tuple(params),
    ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        for field in ("reasons_json", "evidence_ids_json", "source_ids_json", "candidate_snapshot_json"):
            item[field.removesuffix("_json")] = json.loads(item.pop(field))
        result.append(item)
    return result
