"""Append-only persistence for provenance-aware Unit10/11 AI evidence.

Legacy indicator_values is intentionally not read by this module: it lacks
formula-version and input-provenance contracts and cannot be promoted to trusted
AI evidence.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from typing import Any

from radar.analytics.indicators import IndicatorPoint
from radar.analytics.school_signals import SchoolSignal
from radar.analytics.timeframes import Candle


class AIEvidenceStoreError(ValueError):
    """Raised when evidence cannot be safely persisted or queried."""


def _utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise AIEvidenceStoreError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


def _json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _decode(row: sqlite3.Row, *, json_fields: tuple[str, ...]) -> dict[str, Any]:
    result = dict(row)
    for field in json_fields:
        result[field] = json.loads(result.pop(f"{field}_json"))
    return result


def persist_indicator_point(conn: sqlite3.Connection, point: IndicatorPoint) -> str:
    """Append one complete IndicatorPoint and return its deterministic snapshot ID."""
    if not isinstance(conn, sqlite3.Connection):
        raise AIEvidenceStoreError("sqlite_connection_required")
    if not isinstance(point, IndicatorPoint):
        raise AIEvidenceStoreError("indicator_point_required")
    if not point.input_provenance:
        raise AIEvidenceStoreError("indicator_provenance_required")
    if point.input_count != len(point.input_provenance):
        raise AIEvidenceStoreError("indicator_provenance_count_mismatch")

    serialized = point.as_dict()
    provenance = serialized["input_provenance"]
    latest = provenance[-1]
    payload = {
        "indicator": serialized,
        "market_id": point.market_id,
        "source_id": point.source_id,
        "timeframe": point.timeframe,
    }
    snapshot_id = hashlib.sha256(_json(payload).encode("utf-8")).hexdigest()
    created_at = datetime.now(timezone.utc).isoformat()
    conn.execute(
        """INSERT OR IGNORE INTO unit10_indicator_snapshots (
            snapshot_id, indicator_id, formula_id, formula_version, parameters_json,
            market_id, source_id, market_type, contract_id, quote_currency, timeframe,
            candle_id, interval_start, interval_end, source_ts, received_at, evaluated_at,
            status, values_json, output_unit, input_count, input_candle_ids_json,
            input_provenance_json, missing_interval_state, origin, data_state,
            capability_status, volume_unit, volume_semantics, created_at
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            snapshot_id, point.indicator_id, point.formula_id, point.formula_version,
            _json(serialized["parameters"]), point.market_id, point.source_id,
            point.market_type, point.contract_id, point.quote_currency, point.timeframe,
            point.candle_id, point.interval_start.isoformat(), point.interval_end.isoformat(),
            point.source_ts.isoformat(), point.received_at.isoformat(),
            point.evaluated_at.isoformat(), point.status, _json(serialized["values"]),
            point.output_unit, point.input_count, _json(serialized["input_candle_ids"]),
            _json(provenance), point.missing_interval_state, latest["origin"],
            latest["data_state"], latest["capability_status"], point.volume_unit,
            point.volume_semantics, created_at,
        ),
    )
    return snapshot_id


def list_indicator_snapshots(
    conn: sqlite3.Connection,
    *,
    market_id: str,
    source_id: str,
    timeframe: str,
    as_of: datetime,
    indicator_id: str | None = None,
    limit: int = 50,
) -> list[dict[str, Any]]:
    """Read a bounded point-in-time list; freshness and production remain unassessed."""
    if not isinstance(conn, sqlite3.Connection):
        raise AIEvidenceStoreError("sqlite_connection_required")
    if conn.row_factory is None:
        raise AIEvidenceStoreError("sqlite_row_factory_required")
    for value, field in ((market_id, "market_id"), (source_id, "source_id"), (timeframe, "timeframe")):
        if not isinstance(value, str) or not value.strip():
            raise AIEvidenceStoreError(f"{field}_required")
    instant = _utc(as_of, "as_of").isoformat()
    if indicator_id is not None and (not isinstance(indicator_id, str) or not indicator_id.strip()):
        raise AIEvidenceStoreError("indicator_id_invalid")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 50:
        raise AIEvidenceStoreError("limit_out_of_bounds")
    sql = """SELECT * FROM unit10_indicator_snapshots
             WHERE market_id=? AND source_id=? AND timeframe=? AND evaluated_at<=?"""
    args: list[Any] = [market_id.strip(), source_id.strip(), timeframe.strip(), instant]
    if indicator_id is not None:
        sql += " AND indicator_id=?"
        args.append(indicator_id.strip())
    sql += " ORDER BY evaluated_at DESC, indicator_id ASC, snapshot_id ASC LIMIT ?"
    args.append(limit)
    rows = conn.execute(sql, args).fetchall()
    return [
        _decode(row, json_fields=("parameters", "values", "input_candle_ids", "input_provenance"))
        for row in rows
    ]


def persist_school_finding(
    conn: sqlite3.Connection,
    signal: SchoolSignal,
    candle: Candle,
    *,
    evidence_snapshot_ids: tuple[str, ...] | list[str],
) -> str:
    """Append one school finding linked only to matching persisted indicator snapshots."""
    if not isinstance(conn, sqlite3.Connection):
        raise AIEvidenceStoreError("sqlite_connection_required")
    if conn.row_factory is None:
        raise AIEvidenceStoreError("sqlite_row_factory_required")
    if not isinstance(signal, SchoolSignal):
        raise AIEvidenceStoreError("school_signal_required")
    if not isinstance(candle, Candle):
        raise AIEvidenceStoreError("canonical_candle_required")
    candle = candle.validated()
    if not isinstance(evidence_snapshot_ids, (tuple, list)) or not evidence_snapshot_ids:
        raise AIEvidenceStoreError("school_evidence_ids_required")
    if any(not isinstance(item, str) or not item.strip() for item in evidence_snapshot_ids):
        raise AIEvidenceStoreError("school_evidence_id_invalid")
    if len(set(evidence_snapshot_ids)) != len(evidence_snapshot_ids):
        raise AIEvidenceStoreError("school_evidence_ids_duplicate")

    evidence_rows = []
    for snapshot_id in evidence_snapshot_ids:
        row = conn.execute(
            """SELECT market_id, source_id, timeframe, candle_id
               FROM unit10_indicator_snapshots WHERE snapshot_id=?""",
            (snapshot_id,),
        ).fetchone()
        if row is None:
            raise AIEvidenceStoreError("school_evidence_snapshot_missing")
        if (
            row["market_id"] != candle.market_id
            or row["source_id"] != candle.source_id
            or row["timeframe"] != candle.timeframe
            or row["candle_id"] != candle.candle_id
        ):
            raise AIEvidenceStoreError("school_evidence_identity_mismatch")
        evidence_rows.append(snapshot_id)

    observed = list(signal.observed_values)
    payload = {
        "school_id": signal.school_id,
        "rule_version": signal.version,
        "market_id": candle.market_id,
        "source_id": candle.source_id,
        "timeframe": candle.timeframe,
        "candle_id": candle.candle_id,
        "evaluated_at": candle.evaluated_at.isoformat(),
        "status": signal.status,
        "finding": signal.finding,
        "reasons": list(signal.reasons),
        "observed_values": observed,
        "evidence_snapshot_ids": evidence_rows,
    }
    finding_id = hashlib.sha256(_json(payload).encode("utf-8")).hexdigest()
    created_at = datetime.now(timezone.utc).isoformat()
    conn.execute("SAVEPOINT unit22_school_finding_write")
    try:
        conn.execute(
            """INSERT OR IGNORE INTO unit11_school_findings (
                finding_id, school_id, rule_version, market_id, source_id, market_type,
                contract_id, quote_currency, timeframe, candle_id, interval_start,
                interval_end, evaluated_at, status, finding, reasons_json,
                observed_values_json, origin, data_state, capability_status,
                freshness, completeness, production_eligible, created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0,?)""",
            (
                finding_id, signal.school_id, signal.version, candle.market_id,
                candle.source_id, candle.market_type, candle.contract_id,
                candle.quote_currency, candle.timeframe, candle.candle_id,
                candle.start.isoformat(), candle.end.isoformat(),
                candle.evaluated_at.isoformat(), signal.status, signal.finding,
                _json(list(signal.reasons)), _json(observed), candle.origin,
                candle.data_state, candle.capability_status, "UNASSESSED",
                "NOT_ASSESSED", created_at,
            ),
        )
        for position, snapshot_id in enumerate(evidence_rows):
            conn.execute(
                """INSERT OR IGNORE INTO unit11_school_finding_evidence
                   (finding_id, snapshot_id, position) VALUES (?,?,?)""",
                (finding_id, snapshot_id, position),
            )
        conn.execute("RELEASE SAVEPOINT unit22_school_finding_write")
    except Exception:
        conn.execute("ROLLBACK TO SAVEPOINT unit22_school_finding_write")
        conn.execute("RELEASE SAVEPOINT unit22_school_finding_write")
        raise
    return finding_id


def list_school_findings(
    conn: sqlite3.Connection,
    *,
    market_id: str,
    source_id: str,
    timeframe: str,
    as_of: datetime,
    school_id: str | None = None,
    limit: int = 50,
) -> list[dict[str, Any]]:
    """Read bounded persisted findings with their exact indicator snapshot references."""
    if not isinstance(conn, sqlite3.Connection):
        raise AIEvidenceStoreError("sqlite_connection_required")
    if conn.row_factory is None:
        raise AIEvidenceStoreError("sqlite_row_factory_required")
    for value, field in ((market_id, "market_id"), (source_id, "source_id"), (timeframe, "timeframe")):
        if not isinstance(value, str) or not value.strip():
            raise AIEvidenceStoreError(f"{field}_required")
    instant = _utc(as_of, "as_of").isoformat()
    if school_id is not None and (not isinstance(school_id, str) or not school_id.strip()):
        raise AIEvidenceStoreError("school_id_invalid")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 50:
        raise AIEvidenceStoreError("limit_out_of_bounds")
    sql = """SELECT * FROM unit11_school_findings
             WHERE market_id=? AND source_id=? AND timeframe=? AND evaluated_at<=?"""
    args: list[Any] = [market_id.strip(), source_id.strip(), timeframe.strip(), instant]
    if school_id is not None:
        sql += " AND school_id=?"
        args.append(school_id.strip())
    sql += " ORDER BY evaluated_at DESC, school_id ASC, finding_id ASC LIMIT ?"
    args.append(limit)
    rows = conn.execute(sql, args).fetchall()
    results = []
    for row in rows:
        item = _decode(row, json_fields=("reasons", "observed_values"))
        evidence = conn.execute(
            """SELECT snapshot_id FROM unit11_school_finding_evidence
               WHERE finding_id=? ORDER BY position""",
            (item["finding_id"],),
        ).fetchall()
        item["evidence_snapshot_ids"] = [entry["snapshot_id"] for entry in evidence]
        results.append(item)
    return results



class AIEvidenceReadService:
    """Narrow read-only façade for persisted Unit10/11 evidence."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        if not isinstance(connection, sqlite3.Connection):
            raise AIEvidenceStoreError("sqlite_connection_required")
        if connection.row_factory is None:
            raise AIEvidenceStoreError("sqlite_row_factory_required")
        self._connection = connection

    def list_indicators(self, **kwargs: Any) -> list[dict[str, Any]]:
        return list_indicator_snapshots(self._connection, **kwargs)

    def list_school_findings(self, **kwargs: Any) -> list[dict[str, Any]]:
        return list_school_findings(self._connection, **kwargs)
