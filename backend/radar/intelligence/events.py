"""Evidence-graded event records; facts and impact hypotheses stay separate."""
from __future__ import annotations

import json
from datetime import datetime, timezone

EVENT_STATES = {"UNVERIFIED", "REPORTED", "CORROBORATED", "OFFICIAL_CONFIRMED", "DISPUTED", "RETRACTED", "RESOLVED"}
EVENT_TRANSITIONS = {
    "UNVERIFIED": {"UNVERIFIED", "REPORTED", "DISPUTED", "RETRACTED"},
    "REPORTED": {"REPORTED", "CORROBORATED", "OFFICIAL_CONFIRMED", "DISPUTED", "RETRACTED"},
    "CORROBORATED": {"CORROBORATED", "OFFICIAL_CONFIRMED", "DISPUTED", "RETRACTED", "RESOLVED"},
    "OFFICIAL_CONFIRMED": {"OFFICIAL_CONFIRMED", "DISPUTED", "RETRACTED", "RESOLVED"},
    "DISPUTED": {"DISPUTED", "CORROBORATED", "OFFICIAL_CONFIRMED", "RETRACTED", "RESOLVED"},
    "RETRACTED": {"RETRACTED"},
    "RESOLVED": {"RESOLVED", "DISPUTED", "RETRACTED"},
}


def parse_utc(value: str | None, field: str, *, required: bool = False) -> str | None:
    if value is None:
        if required:
            raise ValueError(f"event_{field}_required")
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"event_{field}_invalid")
    try:
        dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"event_{field}_invalid") from exc
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError(f"event_{field}_naive")
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def derive_evidence_state(evidence: list[dict], *, disputed: bool = False, retracted: bool = False) -> str:
    if retracted:
        return "RETRACTED"
    if disputed:
        return "DISPUTED"
    valid = [item for item in evidence if isinstance(item, dict) and item.get("source_id") and item.get("source_family")]
    if any(item.get("is_primary_source") is True for item in valid):
        return "OFFICIAL_CONFIRMED"
    families = {item["source_family"] for item in valid}
    if len(families) >= 2:
        return "CORROBORATED"
    if valid:
        return "REPORTED"
    return "UNVERIFIED"


def validate_event_record(*, event_id: str, event_type: str, factual_description: str,
                          first_seen_at: str, received_at: str, evidence: list[dict],
                          impact_hypotheses: list[dict] | None = None,
                          affected_entities: list[dict] | None = None,
                          occurred_at: str | None = None, announced_at: str | None = None,
                          disputed: bool = False, retracted: bool = False,
                          state_reason: str | None = None) -> dict:
    if not event_id or not event_type or not isinstance(factual_description, str) or not factual_description.strip():
        raise ValueError("event_identity_and_factual_description_required")
    if not isinstance(evidence, list):
        raise ValueError("event_evidence_must_be_list")
    entities = affected_entities or []
    if not isinstance(entities, list) or any(not isinstance(item, dict) or not item.get("entity_id") for item in entities):
        raise ValueError("event_affected_entities_invalid")
    hypotheses = impact_hypotheses or []
    if not isinstance(hypotheses, list):
        raise ValueError("event_impact_hypotheses_must_be_list")
    for item in hypotheses:
        if not isinstance(item, dict) or not item.get("hypothesis") or not item.get("rationale"):
            raise ValueError("event_impact_hypothesis_requires_rationale")
        if "probability" in item or "impact_score" in item:
            raise ValueError("event_numeric_impact_not_calibrated")
    if (disputed or retracted) and not (isinstance(state_reason, str) and state_reason.strip()):
        raise ValueError("event_state_reason_required")
    state = derive_evidence_state(evidence, disputed=disputed, retracted=retracted)
    return {
        "event_id": event_id, "event_type": event_type,
        "factual_description": factual_description.strip(),
        "occurred_at": parse_utc(occurred_at, "occurred_at"),
        "announced_at": parse_utc(announced_at, "announced_at"),
        "first_seen_at": parse_utc(first_seen_at, "first_seen_at", required=True),
        "received_at": parse_utc(received_at, "received_at", required=True),
        "evidence_state": state, "state_reason": state_reason,
        "evidence": evidence, "affected_entities": entities, "impact_hypotheses": hypotheses,
    }


def validate_event_transition(current: str, proposed: str) -> str:
    if current not in EVENT_STATES or proposed not in EVENT_STATES:
        raise ValueError("event_state_invalid")
    if proposed not in EVENT_TRANSITIONS[current]:
        raise ValueError("event_state_transition_forbidden")
    return proposed


def serialize_json(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def persist_event_record(conn, record: dict, *, category: str, recorded_at: str) -> str:
    """Persist an event projection and append every subsequent state revision."""
    import json
    required = {"event_id", "event_type", "factual_description", "first_seen_at",
                "received_at", "evidence_state", "evidence", "impact_hypotheses"}
    if not required <= record.keys():
        raise ValueError("event_record_required_fields_missing")
    stamp = parse_utc(recorded_at, "recorded_at", required=True)
    first_seen = parse_utc(record["first_seen_at"], "first_seen_at", required=True)
    received = parse_utc(record["received_at"], "received_at", required=True)
    if received < first_seen:
        raise ValueError("event_received_before_first_seen")
    resolved_evidence = []
    for evidence_item in record["evidence"]:
        if not isinstance(evidence_item, dict) or not evidence_item.get("source_id"):
            continue
        source = conn.execute(
            "SELECT source_family,source_tier FROM news_sources WHERE source_id=?",
            (evidence_item["source_id"],),
        ).fetchone()
        if source is not None:
            resolved_evidence.append({
                "source_id": evidence_item["source_id"],
                "source_family": source["source_family"],
                "is_primary_source": source["source_tier"] == "PRIMARY",
            })
    persisted_record = dict(record, evidence=resolved_evidence)
    state = record["evidence_state"]
    if state in {"UNVERIFIED", "REPORTED", "CORROBORATED", "OFFICIAL_CONFIRMED"}:
        if derive_evidence_state(resolved_evidence) != state:
            raise ValueError("event_evidence_state_mismatch")
    elif state in {"DISPUTED", "RETRACTED", "RESOLVED"} and not record.get("state_reason"):
        raise ValueError("event_state_reason_required")
    snapshot = json.dumps(persisted_record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    existing = conn.execute("SELECT evidence_state FROM event_intelligence WHERE event_id=?",
                            (record["event_id"],)).fetchone()
    if existing is None:
        revision = 1
        conn.execute(
            """INSERT INTO event_intelligence
               (event_id,event_type,category,factual_description,occurred_at,announced_at,
                first_seen_at,received_at,evidence_state,state_reason,source_refs_json,affected_entities_json,
                impact_hypotheses_json,revision,created_at,updated_at)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (record["event_id"], record["event_type"], category, record["factual_description"],
             record.get("occurred_at"), record.get("announced_at"), record["first_seen_at"],
             record["received_at"], record["evidence_state"], record.get("state_reason"),
             json.dumps(resolved_evidence, ensure_ascii=False, sort_keys=True),
             json.dumps(record.get("affected_entities", []), ensure_ascii=False, sort_keys=True),
             json.dumps(record["impact_hypotheses"], ensure_ascii=False, sort_keys=True),
             revision, stamp, stamp),
        )
    else:
        latest = conn.execute("SELECT snapshot_json FROM event_intelligence_revisions WHERE event_id=? ORDER BY revision DESC LIMIT 1", (record["event_id"],)).fetchone()
        if latest is not None and latest["snapshot_json"] == snapshot:
            return "UNCHANGED"
        validate_event_transition(existing["evidence_state"], record["evidence_state"])
        revision = conn.execute("SELECT COALESCE(MAX(revision),0)+1 FROM event_intelligence_revisions WHERE event_id=?",
                                (record["event_id"],)).fetchone()[0]
        conn.execute(
            """UPDATE event_intelligence SET event_type=?,category=?,factual_description=?,
               occurred_at=?,announced_at=?,received_at=?,evidence_state=?,state_reason=?,source_refs_json=?,
               affected_entities_json=?,impact_hypotheses_json=?,revision=?,updated_at=?
               WHERE event_id=?""",
            (record["event_type"], category, record["factual_description"], record.get("occurred_at"),
             record.get("announced_at"), record["received_at"], record["evidence_state"], record.get("state_reason"),
             json.dumps(record["evidence"], ensure_ascii=False, sort_keys=True),
             json.dumps(record.get("affected_entities", []), ensure_ascii=False, sort_keys=True),
             json.dumps(record["impact_hypotheses"], ensure_ascii=False, sort_keys=True),
             revision, stamp, record["event_id"]),
        )
    conn.execute(
        "INSERT INTO event_intelligence_revisions(event_id,revision,evidence_state,snapshot_json,recorded_at) VALUES(?,?,?,?,?)",
        (record["event_id"], revision, record["evidence_state"], snapshot, stamp),
    )
    return "INSERTED" if revision == 1 else "REVISED"



EVENT_NEWS_MATCH_METHODS = {
    "EXPLICIT_REFERENCE", "OFFICIAL_REFERENCE", "MANUAL_REVIEW",
    "ENTITY_CANDIDATE", "TOPIC_CANDIDATE",
}
EVENT_NEWS_LINK_STATES = {"CANDIDATE", "REVIEWED", "REJECTED"}


def record_event_news_link(conn, *, event_id: str, item_id: str,
                           match_method: str, rationale: str,
                           recorded_at: str, link_state: str = "CANDIDATE",
                           reviewer: str | None = None) -> str:
    """Append an auditable event/news association; never auto-confirms a candidate."""
    if match_method not in EVENT_NEWS_MATCH_METHODS:
        raise ValueError("event_news_match_method_invalid")
    if link_state not in EVENT_NEWS_LINK_STATES:
        raise ValueError("event_news_link_state_invalid")
    if not isinstance(rationale, str) or not rationale.strip():
        raise ValueError("event_news_link_rationale_required")
    if link_state in {"REVIEWED", "REJECTED"} and not (
        isinstance(reviewer, str) and reviewer.strip()
    ):
        raise ValueError("event_news_link_reviewer_required")
    stamp = parse_utc(recorded_at, "recorded_at", required=True)
    event = conn.execute(
        "SELECT 1 FROM event_intelligence WHERE event_id=?", (event_id,)
    ).fetchone()
    if event is None:
        raise ValueError("event_news_event_not_found")
    item = conn.execute(
        """SELECT n.source_id,s.source_family
           FROM news_intelligence_items n
           JOIN news_sources s ON s.source_id=n.source_id
           WHERE n.item_id=?""",
        (item_id,),
    ).fetchone()
    if item is None:
        raise ValueError("event_news_item_or_source_not_found")
    latest = conn.execute(
        """SELECT link_state,match_method,rationale,reviewer,source_id,source_family_snapshot
           FROM event_news_links WHERE event_id=? AND item_id=?
           ORDER BY link_revision DESC LIMIT 1""",
        (event_id, item_id),
    ).fetchone()
    comparable = (link_state, match_method, rationale.strip(),
                  reviewer.strip() if reviewer else None, item["source_id"], item["source_family"])
    if latest is not None and tuple(latest) == comparable:
        return "UNCHANGED"
    revision = conn.execute(
        """SELECT COALESCE(MAX(link_revision),0)+1
           FROM event_news_links WHERE event_id=? AND item_id=?""",
        (event_id, item_id),
    ).fetchone()[0]
    conn.execute(
        """INSERT INTO event_news_links
           (event_id,item_id,link_revision,link_state,match_method,rationale,reviewer,
            source_id,source_family_snapshot,recorded_at)
           VALUES(?,?,?,?,?,?,?,?,?,?)""",
        (event_id,item_id,revision,link_state,match_method,rationale.strip(),
         reviewer.strip() if reviewer else None,item["source_id"],item["source_family"],stamp),
    )
    return "INSERTED" if revision == 1 else "REVISED"


def latest_event_news_links(conn, *, event_id: str) -> list[dict]:
    """Read the latest link revision per event/news pair without erasing history."""
    rows = conn.execute(
        """SELECT l.* FROM event_news_links l
           WHERE l.event_id=?
             AND NOT EXISTS (
               SELECT 1 FROM event_news_links newer
               WHERE newer.event_id=l.event_id AND newer.item_id=l.item_id
                 AND newer.link_revision>l.link_revision
             )
           ORDER BY l.item_id""",
        (event_id,),
    ).fetchall()
    return [dict(row) for row in rows]



_RESTRICTED_EVENT_FIELDS = {
    "weapon", "weapon_model", "weapon_type", "ammunition", "entry_point",
    "attacker_position", "positioning", "movement", "movement_path",
    "action_sequence", "tactical_sequence", "attack_time", "operational_detail",
}
_RESTRICTED_TEXT_MARKERS = (
    "weapon", "ammunition", "entry point", "positioning",
    "movement sequence", "action sequence", "attack time",
)


def sanitize_event_public_context(record: dict, *, multi_event_rollup: bool = False) -> dict:
    """Conservatively redact operational attack detail from public/AI event context.

    This is a first-layer deterministic field/marker filter, not a semantic safety
    classifier. Unclear or newly introduced fields must be reviewed before exposure.
    """
    if not isinstance(record, dict):
        raise ValueError("event_public_context_invalid")
    redacted: list[str] = []

    def scrub(value, path: str):
        if isinstance(value, dict):
            result = {}
            for key, child in value.items():
                normalized = str(key).strip().casefold()
                if normalized in _RESTRICTED_EVENT_FIELDS:
                    redacted.append(path + "." + str(key))
                    continue
                if multi_event_rollup and normalized in {"casualty_count", "casualties", "killed", "injured"}:
                    redacted.append(path + "." + str(key))
                    continue
                result[key] = scrub(child, path + "." + str(key))
            return result
        if isinstance(value, list):
            return [scrub(item, path + "[]") for item in value]
        if isinstance(value, str):
            lowered = value.casefold()
            if any(marker in lowered for marker in _RESTRICTED_TEXT_MARKERS):
                redacted.append(path)
                return "[REDACTED_OPERATIONAL_DETAIL]"
            return value
        return value

    safe = scrub(record, "event")
    safe["safety_filter_version"] = "1"
    safe["safety_redaction_state"] = "REDACTED" if redacted else "NO_MATCH"
    safe["redacted_field_paths"] = sorted(set(redacted))
    return safe


EVENT_NEWS_MATCH_METHODS = {
    "EXPLICIT_REFERENCE", "OFFICIAL_REFERENCE", "MANUAL_REVIEW",
    "ENTITY_CANDIDATE", "TOPIC_CANDIDATE",
}
EVENT_NEWS_LINK_STATES = {"CANDIDATE", "REVIEWED", "REJECTED"}


def record_event_news_link(conn, *, event_id: str, item_id: str,
                           match_method: str, rationale: str,
                           recorded_at: str, link_state: str = "CANDIDATE",
                           reviewer: str | None = None) -> str:
    """Append an auditable event/news association; never auto-confirms a candidate."""
    if match_method not in EVENT_NEWS_MATCH_METHODS:
        raise ValueError("event_news_match_method_invalid")
    if link_state not in EVENT_NEWS_LINK_STATES:
        raise ValueError("event_news_link_state_invalid")
    if not isinstance(rationale, str) or not rationale.strip():
        raise ValueError("event_news_link_rationale_required")
    if link_state in {"REVIEWED", "REJECTED"} and not (
        isinstance(reviewer, str) and reviewer.strip()
    ):
        raise ValueError("event_news_link_reviewer_required")
    stamp = parse_utc(recorded_at, "recorded_at", required=True)
    event = conn.execute(
        "SELECT 1 FROM event_intelligence WHERE event_id=?", (event_id,)
    ).fetchone()
    if event is None:
        raise ValueError("event_news_event_not_found")
    item = conn.execute(
        """SELECT n.source_id,s.source_family
           FROM news_intelligence_items n
           JOIN news_sources s ON s.source_id=n.source_id
           WHERE n.item_id=?""",
        (item_id,),
    ).fetchone()
    if item is None:
        raise ValueError("event_news_item_or_source_not_found")
    latest = conn.execute(
        """SELECT link_state,match_method,rationale,reviewer,source_id,source_family_snapshot
           FROM event_news_links WHERE event_id=? AND item_id=?
           ORDER BY link_revision DESC LIMIT 1""",
        (event_id, item_id),
    ).fetchone()
    comparable = (link_state, match_method, rationale.strip(),
                  reviewer.strip() if reviewer else None, item["source_id"], item["source_family"])
    if latest is not None and tuple(latest) == comparable:
        return "UNCHANGED"
    revision = conn.execute(
        """SELECT COALESCE(MAX(link_revision),0)+1
           FROM event_news_links WHERE event_id=? AND item_id=?""",
        (event_id, item_id),
    ).fetchone()[0]
    conn.execute(
        """INSERT INTO event_news_links
           (event_id,item_id,link_revision,link_state,match_method,rationale,reviewer,
            source_id,source_family_snapshot,recorded_at)
           VALUES(?,?,?,?,?,?,?,?,?,?)""",
        (event_id,item_id,revision,link_state,match_method,rationale.strip(),
         reviewer.strip() if reviewer else None,item["source_id"],item["source_family"],stamp),
    )
    return "INSERTED" if revision == 1 else "REVISED"


def latest_event_news_links(conn, *, event_id: str) -> list[dict]:
    """Read the latest link revision per event/news pair without erasing history."""
    rows = conn.execute(
        """SELECT l.* FROM event_news_links l
           WHERE l.event_id=?
             AND NOT EXISTS (
               SELECT 1 FROM event_news_links newer
               WHERE newer.event_id=l.event_id AND newer.item_id=l.item_id
                 AND newer.link_revision>l.link_revision
             )
           ORDER BY l.item_id""",
        (event_id,),
    ).fetchall()
    return [dict(row) for row in rows]



_RESTRICTED_EVENT_FIELDS = {
    "weapon", "weapon_model", "weapon_type", "ammunition", "entry_point",
    "attacker_position", "positioning", "movement", "movement_path",
    "action_sequence", "tactical_sequence", "attack_time", "operational_detail",
}
_RESTRICTED_TEXT_MARKERS = (
    "weapon", "ammunition", "entry point", "positioning",
    "movement sequence", "action sequence", "attack time",
)


def sanitize_event_public_context(record: dict, *, multi_event_rollup: bool = False) -> dict:
    """Conservatively redact operational attack detail from public/AI event context.

    This is a first-layer deterministic field/marker filter, not a semantic safety
    classifier. Unclear or newly introduced fields must be reviewed before exposure.
    """
    if not isinstance(record, dict):
        raise ValueError("event_public_context_invalid")
    redacted: list[str] = []

    def scrub(value, path: str):
        if isinstance(value, dict):
            result = {}
            for key, child in value.items():
                normalized = str(key).strip().casefold()
                if normalized in _RESTRICTED_EVENT_FIELDS:
                    redacted.append(path + "." + str(key))
                    continue
                if multi_event_rollup and normalized in {"casualty_count", "casualties", "killed", "injured"}:
                    redacted.append(path + "." + str(key))
                    continue
                result[key] = scrub(child, path + "." + str(key))
            return result
        if isinstance(value, list):
            return [scrub(item, path + "[]") for item in value]
        if isinstance(value, str):
            lowered = value.casefold()
            if any(marker in lowered for marker in _RESTRICTED_TEXT_MARKERS):
                redacted.append(path)
                return "[REDACTED_OPERATIONAL_DETAIL]"
            return value
        return value

    safe = scrub(record, "event")
    safe["safety_filter_version"] = "1"
    safe["safety_redaction_state"] = "REDACTED" if redacted else "NO_MATCH"
    safe["redacted_field_paths"] = sorted(set(redacted))
    return safe
