"""SQLite persistence for canonical Unit 09 on-chain observations.

This store is append-only: exact provider replays are idempotent, while reuse
of an identity with different evidence is rejected. It never infers wallets,
trade intent, USD value, or provider capability.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone

from radar.onchain.observations import OnchainObservation


class OnchainPersistenceError(ValueError):
    """Raised when an observation conflicts with immutable stored evidence."""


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
        if existing["observation_id"] != item.observation_id or existing["canonical_payload_json"] != canonical:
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
    return [json.loads(row["canonical_payload_json"]) for row in rows]
