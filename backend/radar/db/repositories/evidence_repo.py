import json
from radar.db.canonical import sha256_hex
from radar.db.repositories.base import BaseRepository, now_utc

TARGET_TABLES = {
    "signal":       ("signals",       "id"),
    "analysis_run": ("analysis_runs", "id"),
    "alert":        ("alerts",        "id"),
    "message":      ("messages",      "id"),
    "prediction":   ("prediction_history", "id"),
}


class EvidenceRepo(BaseRepository):
    table = "evidence"

    def insert(self, *, id, kind, source, observed_at, payload_json,
               source_ts=None, quality_score=None):
        checksum = sha256_hex(payload_json)
        self.conn.execute(
            """INSERT INTO evidence
               (id, kind, source, source_ts, observed_at, payload_json,
                quality_score, checksum)
               VALUES (?,?,?,?,?,?,?,?)""",
            (id, kind, source, source_ts, observed_at, payload_json,
             quality_score, checksum),
        )
        return id


class EvidenceLinkRepo(BaseRepository):
    table = "evidence_links"

    def create(self, *, evidence_id, target_type, target_id, role="supporting"):
        if target_type not in TARGET_TABLES:
            raise ValueError(f"unknown target_type: {target_type}")
        if not self.conn.execute(
            "SELECT 1 FROM evidence WHERE id = ? LIMIT 1", (evidence_id,)
        ).fetchone():
            raise ValueError(f"evidence {evidence_id} does not exist")
        table, id_col = TARGET_TABLES[target_type]
        if not self.conn.execute(
            f"SELECT 1 FROM {table} WHERE {id_col} = ? LIMIT 1", (target_id,)
        ).fetchone():
            raise ValueError(f"target {target_type}:{target_id} does not exist")
        self.conn.execute(
            """INSERT INTO evidence_links
               (evidence_id, target_type, target_id, role, created_at)
               VALUES (?,?,?,?,?)""",
            (evidence_id, target_type, target_id, role, now_utc()),
        )


def verify_snapshot_hash(conn, snapshot_id: str) -> tuple[bool, str | None]:
    row = conn.execute(
        """SELECT snapshot_json, snapshot_hash, evidence_count, evidence_ids_json
           FROM analysis_evidence_snapshots WHERE id = ?""",
        (snapshot_id,),
    ).fetchone()
    if row is None:
        return False, "snapshot not found"

    recalculated = sha256_hex(row["snapshot_json"])
    if recalculated != row["snapshot_hash"]:
        return False, "snapshot_hash mismatch"

    try:
        ids = json.loads(row["evidence_ids_json"])
    except Exception as e:
        return False, f"evidence_ids_json invalid: {e}"
    if not isinstance(ids, list):
        return False, "evidence_ids_json is not a list"
    if not all(isinstance(x, str) for x in ids):
        return False, "evidence_ids_json contains non-string ids"
    if len(set(ids)) != len(ids):
        return False, "evidence_ids_json contains duplicates"

    if len(ids) != row["evidence_count"]:
        return False, (f"evidence_count mismatch: "
                       f"{row['evidence_count']} != len(ids)={len(ids)}")

    try:
        snap = json.loads(row["snapshot_json"])
    except Exception as e:
        return False, f"snapshot_json invalid: {e}"
    if not isinstance(snap, dict):
        return False, "snapshot_json is not an object"
    snap_items = snap.get("evidence")
    if not isinstance(snap_items, list):
        return False, "snapshot_json['evidence'] is not a list"
    snap_ids_list: list[str] = []
    for i, item in enumerate(snap_items):
        if not isinstance(item, dict):
            return False, f"snapshot_json['evidence'][{i}] is not an object"
        sid_val = item.get("id")
        if not isinstance(sid_val, str) or not sid_val:
            return False, f"snapshot_json['evidence'][{i}]['id'] missing/invalid"
        snap_ids_list.append(sid_val)
    if len(set(snap_ids_list)) != len(snap_ids_list):
        return False, "snapshot_json['evidence'] contains duplicate ids"

    if set(ids) != set(snap_ids_list):
        missing = sorted(set(ids) - set(snap_ids_list))
        extra = sorted(set(snap_ids_list) - set(ids))
        return False, (f"evidence_ids mismatch: missing={missing[:3]} "
                       f"extra={extra[:3]}")

    if len(snap_items) != row["evidence_count"]:
        return False, (f"snapshot_json has {len(snap_items)} items, "
                       f"evidence_count={row['evidence_count']}")
    return True, None
