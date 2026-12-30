"""Point-in-time macro vintage selection over Unit 06 persisted observations."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable


def _parse_aware(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}_missing")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field}_invalid") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}_naive")
    return parsed.astimezone(timezone.utc)


def select_macro_vintages_as_of(rows: Iterable[dict], *, as_of: str) -> list[dict]:
    """Select the latest vintage actually observable by as_of for each observation date.

    Rows without ALFRED-style vintage dates are returned as UNVERIFIED_NO_VINTAGE,
    never upgraded to point-in-time revision-safe evidence by inference.
    """
    cutoff = _parse_aware(as_of, "as_of")
    selected: dict[str, dict] = {}
    for raw in rows:
        row = dict(raw)
        observation_date = row.get("observation_date")
        if not isinstance(observation_date, str):
            continue
        try:
            period_date = datetime.strptime(observation_date, "%Y-%m-%d").date()
        except ValueError:
            continue
        if period_date > cutoff.date():
            continue
        source_ts = row.get("source_ts")
        received_at = row.get("received_at")
        if not source_ts or not received_at:
            continue
        try:
            source_time = _parse_aware(source_ts, "source_ts")
            receive_time = _parse_aware(received_at, "received_at")
        except ValueError:
            continue
        if source_time > cutoff or receive_time > cutoff:
            continue
        vintage_start = row.get("realtime_start")
        vintage_end = row.get("realtime_end")
        no_vintage = not vintage_start or vintage_start == "0001-01-01"
        if not no_vintage:
            try:
                start_date = datetime.strptime(vintage_start, "%Y-%m-%d").date()
                end_date = datetime.strptime(vintage_end, "%Y-%m-%d").date() if vintage_end and vintage_end != "9999-12-31" else None
            except ValueError:
                continue
            if start_date > cutoff.date() or (end_date is not None and end_date < cutoff.date()):
                continue
        candidate = dict(row)
        candidate["as_of_state"] = "UNVERIFIED_NO_VINTAGE" if no_vintage else "VINTAGE_VERIFIED_AS_OF"
        current = selected.get(observation_date)
        rank = vintage_start if not no_vintage else "0001-01-01"
        current_rank = (current or {}).get("realtime_start") or "0001-01-01"
        if current is None or rank > current_rank:
            selected[observation_date] = candidate
    return [selected[key] for key in sorted(selected)]


def fetch_macro_vintages_as_of(conn, *, instrument_id: str, source_id: str, as_of: str) -> list[dict]:
    """Read existing Unit 06 macro_data without altering its schema or vintage history."""
    cutoff = _parse_aware(as_of, "as_of")
    rows = conn.execute(
        """SELECT instrument_id,source_id,data_category,observation_date,value,unit,
                  source_ts,received_at,realtime_start,realtime_end,is_revised,is_derived,
                  clock_skew_suspected,source_reliability
           FROM macro_data WHERE instrument_id=? AND source_id=?
           ORDER BY observation_date,realtime_start""",
        (instrument_id, source_id),
    ).fetchall()
    return select_macro_vintages_as_of((dict(row) for row in rows), as_of=cutoff.isoformat())


SERIES_FREQUENCIES = {"DAILY", "WEEKLY", "MONTHLY", "QUARTERLY", "ANNUAL", "IRREGULAR"}
SEASONAL_ADJUSTMENTS = {"SA", "NSA", "NOT_APPLICABLE", "UNVERIFIED"}
RELEASE_STATES = {"SCHEDULED", "RELEASED", "DELAYED", "CANCELLED", "UNKNOWN"}


def validate_series_definition(*, series_id: str, provider: str, unit: str,
                               frequency: str, geography: str,
                               seasonal_adjustment: str, source_url: str) -> dict:
    if not all(isinstance(value, str) and value.strip() for value in
               (series_id, provider, unit, geography, source_url)):
        raise ValueError("macro_series_required_metadata_missing")
    if frequency not in SERIES_FREQUENCIES:
        raise ValueError("macro_series_frequency_unverified")
    if seasonal_adjustment not in SEASONAL_ADJUSTMENTS:
        raise ValueError("macro_series_seasonal_adjustment_unverified")
    from urllib.parse import urlsplit
    parsed = urlsplit(source_url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("macro_series_source_url_invalid")
    return {"series_id":series_id, "provider":provider, "unit":unit,
            "frequency":frequency, "geography":geography,
            "seasonal_adjustment":seasonal_adjustment, "source_url":source_url}


def normalize_release_event(*, release_id: str, series_id: str, provider: str,
                            scheduled_at: str, source_timezone: str,
                            received_at: str, state: str = "SCHEDULED",
                            actual_release_at: str | None = None,
                            source_reference: str | None = None) -> dict:
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    if not release_id or not series_id or not provider:
        raise ValueError("macro_release_identity_required")
    try:
        ZoneInfo(source_timezone)
    except (ZoneInfoNotFoundError, TypeError, ValueError) as exc:
        raise ValueError("macro_release_timezone_invalid") from exc
    scheduled = _parse_aware(scheduled_at, "scheduled_at")
    received = _parse_aware(received_at, "received_at")
    actual = _parse_aware(actual_release_at, "actual_release_at") if actual_release_at else None
    if state not in RELEASE_STATES:
        raise ValueError("macro_release_state_invalid")
    if state == "RELEASED" and actual is None:
        raise ValueError("macro_release_actual_time_required")
    if actual and actual > received:
        raise ValueError("macro_release_actual_after_receipt")
    if state != "RELEASED" and actual is not None:
        raise ValueError("macro_release_actual_time_state_mismatch")
    return {"release_id":release_id, "series_id":series_id, "provider":provider,
            "scheduled_at_utc":scheduled.isoformat(timespec="seconds").replace("+00:00","Z"),
            "source_timezone":source_timezone,
            "actual_release_at":actual.isoformat(timespec="seconds").replace("+00:00","Z") if actual else None,
            "received_at":received.isoformat(timespec="seconds").replace("+00:00","Z"),
            "state":state, "source_reference":source_reference}


def persist_macro_release(conn, record: dict) -> str:
    import json
    required = {"release_id","series_id","provider","scheduled_at_utc","source_timezone","received_at","state"}
    if not required <= record.keys():
        raise ValueError("macro_release_required_fields_missing")
    snapshot = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",",":"))
    existing = conn.execute("SELECT state,scheduled_at_utc,source_timezone,actual_release_at,received_at,source_reference FROM macro_release_events WHERE release_id=?",
                            (record["release_id"],)).fetchone()
    if existing is None:
        revision = 1
        conn.execute(
            """INSERT INTO macro_release_events
               (release_id,series_id,provider,scheduled_at_utc,source_timezone,actual_release_at,
                received_at,state,source_reference,revision)
               VALUES(?,?,?,?,?,?,?,?,?,?)""",
            (record["release_id"],record["series_id"],record["provider"],record["scheduled_at_utc"],
             record["source_timezone"],record.get("actual_release_at"),record["received_at"],
             record["state"],record.get("source_reference"),revision))
        result = "INSERTED"
    else:
        comparable = ("scheduled_at_utc","source_timezone","actual_release_at","received_at","state","source_reference")
        if all(existing[key] == record.get(key) for key in comparable):
            return "UNCHANGED"
        allowed = {
            "SCHEDULED":{"SCHEDULED","RELEASED","DELAYED","CANCELLED"},
            "DELAYED":{"DELAYED","RELEASED","CANCELLED"},
            "RELEASED":{"RELEASED"},
            "CANCELLED":{"CANCELLED"},
            "UNKNOWN":{"UNKNOWN","SCHEDULED","RELEASED","DELAYED","CANCELLED"},
        }
        if record["state"] not in allowed.get(existing["state"], set()):
            raise ValueError("macro_release_transition_forbidden")
        revision = conn.execute("SELECT COALESCE(MAX(revision),0)+1 FROM macro_release_revisions WHERE release_id=?",
                                (record["release_id"],)).fetchone()[0]
        conn.execute(
            """UPDATE macro_release_events SET scheduled_at_utc=?,source_timezone=?,actual_release_at=?,
               received_at=?,state=?,source_reference=?,revision=? WHERE release_id=?""",
            (record["scheduled_at_utc"],record["source_timezone"],record.get("actual_release_at"),
             record["received_at"],record["state"],record.get("source_reference"),revision,record["release_id"]))
        result = "REVISED"
    conn.execute(
        "INSERT INTO macro_release_revisions(release_id,revision,state,snapshot_json,recorded_at) VALUES(?,?,?,?,?)",
        (record["release_id"],revision,record["state"],snapshot,record["received_at"]))
    return result


def validate_macro_observation(observation: dict, series: dict) -> dict:
    """Validate an observation against its explicit series unit and period semantics."""
    if not isinstance(observation, dict) or not isinstance(series, dict):
        raise ValueError("macro_observation_or_series_invalid")
    if not observation.get("observation_date") or not observation.get("unit"):
        raise ValueError("macro_observation_period_or_unit_missing")
    try:
        period = datetime.strptime(observation["observation_date"], "%Y-%m-%d").date()
    except (TypeError, ValueError) as exc:
        raise ValueError("macro_observation_date_invalid") from exc
    if observation["unit"] != series.get("unit"):
        raise ValueError("macro_observation_unit_mismatch")
    try:
        value = float(observation["value"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("macro_observation_value_invalid") from exc
    import math
    if not math.isfinite(value):
        raise ValueError("macro_observation_value_non_finite")
    source_time = _parse_aware(observation["source_ts"], "source_ts")
    received_time = _parse_aware(observation["received_at"], "received_at")
    if source_time > received_time:
        raise ValueError("macro_source_timestamp_after_receipt")
    return {**observation, "observation_period": period.isoformat(), "value": value,
            "validation_state": "VALIDATED_METADATA_ONLY"}
