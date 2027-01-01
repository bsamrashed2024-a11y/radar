"""SQLite persistence for canonical Unit 09 on-chain observations.

This store is append-only: exact provider replays are idempotent, while reuse
of an identity with different evidence is rejected. It never infers wallets,
trade intent, USD value, or provider capability.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone

from radar.onchain.observations import OnchainObservation


class OnchainPersistenceError(ValueError):
    """Raised when an observation conflicts with immutable stored evidence."""


_HASH_32 = re.compile(r"^0x[0-9a-fA-F]{64}$")
_SHA_256 = re.compile(r"^[0-9a-fA-F]{64}$")
_ALLOWED_FINALITY_TRANSITIONS = {
    "UNKNOWN": {"PROVISIONAL", "CONFIRMED", "FINALIZED", "ORPHANED"},
    "PROVISIONAL": {"CONFIRMED", "FINALIZED", "ORPHANED"},
    "CONFIRMED": {"FINALIZED", "ORPHANED"},
    "FINALIZED": {"ORPHANED"},
    "ORPHANED": set(),
}


def _utc_text(value: datetime, field: str) -> str:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise OnchainPersistenceError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc).isoformat()


def persist_observation(conn: sqlite3.Connection, item: OnchainObservation) -> str:
    """Insert an observation or return UNCHANGED for an exact replay."""
    if not isinstance(item, OnchainObservation):
        raise OnchainPersistenceError("canonical_observation_required")
    payload = item.as_dict()
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    existing = conn.execute(
        "SELECT observation_id,canonical_payload_json FROM onchain_observations WHERE idempotency_key=?",
        (item.idempotency_key,),
    ).fetchone()
    if existing is not None:
        if existing[0] != item.observation_id or existing[1] != canonical:
            raise OnchainPersistenceError("onchain_idempotency_payload_conflict")
        return "UNCHANGED"

    created_at = datetime.now(timezone.utc).isoformat()
    try:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute(
            """INSERT INTO onchain_observations(
                observation_id,idempotency_key,chain_id,block_height,block_hash,
                transaction_hash,transaction_index,event_index,asset_id,token_standard,
                token_decimals,raw_amount,normalized_amount,sender_address,recipient_address,
                event_type,block_time,first_seen_at,received_at,ingested_at,evaluated_at,
                source_id,adapter_version,source_reference,payload_sha256,finality,data_state,
                origin,completeness,freshness,limitations_json,canonical_payload_json,created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                item.observation_id, item.idempotency_key, item.chain_id, item.block_height,
                item.block_hash.lower(), item.transaction_hash.lower(), item.transaction_index,
                item.event_index, item.asset_id, item.token_standard, item.token_decimals,
                str(item.raw_amount), format(item.normalized_amount, "f"), item.sender_address,
                item.recipient_address, item.event_type.value, _utc_text(item.block_time, "block_time"),
                _utc_text(item.first_seen_at, "first_seen_at"), _utc_text(item.received_at, "received_at"),
                _utc_text(item.ingested_at, "ingested_at"), _utc_text(item.evaluated_at, "evaluated_at"),
                item.source_id, item.adapter_version, item.source_reference, item.payload_sha256.lower(),
                item.finality.value, item.data_state.value, item.origin, item.completeness,
                item.freshness, json.dumps(list(item.limitations), separators=(",", ":")),
                canonical, created_at,
            ),
        )
        conn.execute("COMMIT")
    except sqlite3.IntegrityError as exc:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise OnchainPersistenceError("onchain_observation_identity_conflict") from exc
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    return "INSERTED"


def list_observations_as_of(
    conn: sqlite3.Connection,
    *,
    as_of: datetime,
    chain_id: str | None = None,
    asset_id: str | None = None,
    limit: int = 500,
) -> list[dict[str, object]]:
    """Return only records known and ingested by the requested historical instant."""
    instant = _utc_text(as_of, "as_of")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 5000:
        raise OnchainPersistenceError("limit_out_of_bounds")
    clauses = ["first_seen_at <= ?", "ingested_at <= ?"]
    params: list[object] = [instant, instant]
    if chain_id is not None:
        if not isinstance(chain_id, str) or not chain_id.strip():
            raise OnchainPersistenceError("chain_id_invalid")
        clauses.append("chain_id = ?")
        params.append(chain_id.strip())
    if asset_id is not None:
        if not isinstance(asset_id, str) or not asset_id.strip():
            raise OnchainPersistenceError("asset_id_invalid")
        clauses.append("asset_id = ?")
        params.append(asset_id.strip())
    params.append(limit)
    rows = conn.execute(
        "SELECT canonical_payload_json FROM onchain_observations WHERE "
        + " AND ".join(clauses)
        + " ORDER BY block_time DESC, chain_id, transaction_index, event_index LIMIT ?",
        params,
    ).fetchall()
    results: list[dict[str, object]] = []
    for row in rows:
        payload = json.loads(row[0])
        event = conn.execute(
            """SELECT new_finality, observed_at, canonical_block_hash
               FROM onchain_finality_events
               WHERE observation_id=? AND observed_at<=?
               ORDER BY observed_at DESC, created_at DESC LIMIT 1""",
            (payload["observation_id"], instant),
        ).fetchone()
        payload["effective_finality"] = event[0] if event is not None else payload["finality"]
        payload["finality_observed_at"] = event[1] if event is not None else None
        payload["canonical_block_hash"] = event[2] if event is not None else payload["block_hash"]
        payload["reorg_detected"] = payload["effective_finality"] == "ORPHANED"
        if payload["reorg_detected"]:
            payload["freshness"] = "STALE"
        results.append(payload)
    return results


def record_finality_event(
    conn: sqlite3.Connection,
    *,
    observation_id: str,
    previous_finality: str,
    new_finality: str,
    block_hash: str,
    canonical_block_hash: str,
    observed_at: datetime,
    source_id: str,
    source_reference: str,
    evidence_sha256: str,
    reason: str,
) -> str:
    """Append a verifiable finality/reorg observation without rewriting the base record."""
    if not isinstance(observation_id, str) or not observation_id.strip():
        raise OnchainPersistenceError("observation_id_required")
    if not isinstance(previous_finality, str) or previous_finality not in _ALLOWED_FINALITY_TRANSITIONS:
        raise OnchainPersistenceError("previous_finality_invalid")
    if not isinstance(new_finality, str) or new_finality not in {"PROVISIONAL", "CONFIRMED", "FINALIZED", "ORPHANED"}:
        raise OnchainPersistenceError("new_finality_invalid")
    if not isinstance(block_hash, str) or not _HASH_32.fullmatch(block_hash):
        raise OnchainPersistenceError("block_hash_invalid")
    if not isinstance(canonical_block_hash, str) or not _HASH_32.fullmatch(canonical_block_hash):
        raise OnchainPersistenceError("canonical_block_hash_invalid")
    if not isinstance(source_id, str) or not source_id.strip():
        raise OnchainPersistenceError("source_id_required")
    if not isinstance(source_reference, str) or not source_reference.strip():
        raise OnchainPersistenceError("source_reference_required")
    if not isinstance(evidence_sha256, str) or not _SHA_256.fullmatch(evidence_sha256):
        raise OnchainPersistenceError("evidence_sha256_invalid")
    if not isinstance(reason, str) or not reason.strip():
        raise OnchainPersistenceError("reason_required")
    observed = _utc_text(observed_at, "observed_at")
    block_hash = block_hash.lower()
    canonical_block_hash = canonical_block_hash.lower()
    if new_finality == "ORPHANED":
        if canonical_block_hash == block_hash:
            raise OnchainPersistenceError("orphan_requires_canonical_hash_mismatch")
    elif canonical_block_hash != block_hash:
        raise OnchainPersistenceError("canonical_hash_mismatch_requires_orphaned_state")
    payload = {
        "observation_id": observation_id,
        "previous_finality": previous_finality,
        "new_finality": new_finality,
        "block_hash": block_hash,
        "canonical_block_hash": canonical_block_hash,
        "observed_at": observed,
        "source_id": source_id.strip(),
        "source_reference": source_reference.strip(),
        "evidence_sha256": evidence_sha256.lower(),
        "reason": reason.strip(),
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    idempotency_key = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    event_id = idempotency_key

    existing = conn.execute(
        "SELECT event_id,canonical_payload_json FROM onchain_finality_events WHERE idempotency_key=?",
        (idempotency_key,),
    ).fetchone()
    if existing is not None:
        if existing[0] != event_id or existing[1] != canonical:
            raise OnchainPersistenceError("finality_event_idempotency_conflict")
        return "UNCHANGED"

    base = conn.execute(
        "SELECT block_hash,finality,ingested_at FROM onchain_observations WHERE observation_id=?",
        (observation_id,),
    ).fetchone()
    if base is None:
        raise OnchainPersistenceError("observation_not_found")
    if str(base[0]).lower() != block_hash:
        raise OnchainPersistenceError("finality_event_block_hash_mismatch")
    if observed < base[2]:
        raise OnchainPersistenceError("finality_event_before_observation_ingested")
    latest = conn.execute(
        """SELECT new_finality, observed_at FROM onchain_finality_events
           WHERE observation_id=? ORDER BY observed_at DESC, created_at DESC LIMIT 1""",
        (observation_id,),
    ).fetchone()
    current = latest[0] if latest is not None else base[1]
    previous_at = latest[1] if latest is not None else None
    if current != previous_finality:
        raise OnchainPersistenceError("finality_transition_previous_state_mismatch")
    if new_finality not in _ALLOWED_FINALITY_TRANSITIONS[current]:
        raise OnchainPersistenceError("finality_transition_not_allowed")
    if previous_at is not None and observed < previous_at:
        raise OnchainPersistenceError("finality_event_time_regressed")

    created_at = datetime.now(timezone.utc).isoformat()
    try:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute(
            """INSERT INTO onchain_finality_events(
                event_id,idempotency_key,observation_id,previous_finality,new_finality,
                block_hash,canonical_block_hash,observed_at,source_id,source_reference,
                evidence_sha256,reason,canonical_payload_json,created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                event_id, idempotency_key, observation_id, previous_finality, new_finality,
                block_hash, canonical_block_hash, observed, source_id.strip(),
                source_reference.strip(), evidence_sha256.lower(), reason.strip(),
                canonical, created_at,
            ),
        )
        conn.execute("COMMIT")
    except sqlite3.IntegrityError as exc:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise OnchainPersistenceError("finality_event_identity_conflict") from exc
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    return "INSERTED"
