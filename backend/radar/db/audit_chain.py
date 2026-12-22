"""سلسلة هاش للتدقيق: ذرّية + GENESIS + verify."""
import sqlite3
import time
from datetime import datetime, timezone
from uuid import uuid4

from radar.db.canonical import GENESIS_HASH, audit_row_hash
from radar.db.connection import transaction


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def append_audit(
    conn: sqlite3.Connection,
    *,
    actor: str,
    action: str,
    entity: str,
    entity_id: str | None = None,
    payload_json: str | None = None,
    max_retries: int = 5,
) -> str:
    ts = _now_utc()
    last_error: Exception | None = None

    for attempt in range(max_retries):
        try:
            with transaction(conn, immediate=True):
                row = conn.execute(
                    "SELECT row_hash FROM audit_log ORDER BY rowid DESC LIMIT 1"
                ).fetchone()
                prev = row["row_hash"] if row else GENESIS_HASH

                new_id = str(uuid4())
                payload = {
                    "ts_utc": ts, "actor": actor, "action": action,
                    "entity": entity, "entity_id": entity_id,
                    "payload_json": payload_json,
                }
                row_hash = audit_row_hash(prev, payload)

                conn.execute(
                    """INSERT INTO audit_log
                       (id, ts_utc, actor, action, entity, entity_id,
                        payload_json, prev_hash, row_hash)
                       VALUES (?,?,?,?,?,?,?,?,?)""",
                    (new_id, ts, actor, action, entity, entity_id,
                     payload_json, prev, row_hash),
                )
            return new_id

        except sqlite3.IntegrityError as e:
            msg = str(e).lower()
            if ("audit_log.prev_hash" in msg
                    or "audit_log.row_hash" in msg
                    or "unique constraint failed: audit_log" in msg):
                last_error = e
                if attempt < max_retries - 1:
                    time.sleep(0.05 * (2 ** attempt))
                    continue
                raise
            raise

        except sqlite3.OperationalError as e:
            if "locked" in str(e).lower() and attempt < max_retries - 1:
                last_error = e
                time.sleep(0.05 * (2 ** attempt))
                continue
            raise

    if last_error:
        raise last_error
    raise RuntimeError("append_audit failed without exception")


def verify_audit_chain(conn: sqlite3.Connection) -> tuple[bool, str | None]:
    rows = conn.execute(
        "SELECT * FROM audit_log ORDER BY rowid ASC"
    ).fetchall()
    if not rows:
        return True, None
    expected_prev = GENESIS_HASH
    for r in rows:
        if r["prev_hash"] != expected_prev:
            return False, f"prev_hash mismatch at {r['id']}"
        recalculated = audit_row_hash(expected_prev, dict(r))
        if r["row_hash"] != recalculated:
            return False, f"row_hash mismatch at {r['id']}"
        expected_prev = r["row_hash"]
    return True, None
