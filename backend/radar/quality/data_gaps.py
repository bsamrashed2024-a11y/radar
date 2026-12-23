"""Data Gaps Detector — المكوّن 5.

- فجوة مؤهلة: ≥ 2 شمعة متتالية مفقودة.
- لا افتراض بوجود شمعة قبل أول سجل أو بعد آخر سجل.
- source_id يُحل بمرحلتين صريحتين (بلا افتراض علاقات).
- عند تعدد مصادر OHLCV المعروفة → توقف، لا انتقال للمرحلة الثانية.
- عند عدم توفر source_id → لا تسجيل في data_gaps (NOT NULL)، بل data_quality.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone, timedelta
from typing import Any

GAP_MIN_CANDLES = 2

TIMEFRAME_SECONDS = {
    "1m": 60,
    "5m": 300,
    "15m": 900,
    "30m": 1800,
    "1h": 3600,
    "4h": 14400,
    "1d": 86400,
}


def _parse_iso(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _norm_ts(ts: str) -> str:
    """تطبيع الطوابع: نُحوّل ...000Z (3 أصفار) → ...000000Z (6 أصفار)."""
    if len(ts) >= 1 and ts.endswith("Z") and "." in ts:
        base, frac = ts.split(".", 1)
        frac = frac[:-1]  # احذف Z
        frac = frac.ljust(6, "0")[:6]
        return f"{base}.{frac}Z"
    return ts


def _resolve_via_ohlcv_source(conn: sqlite3.Connection, market_id: str) -> tuple[str | None, str]:
    rows = conn.execute(
        """SELECT DISTINCT o.source AS src
           FROM ohlcv o
           WHERE o.market_id = ? AND o.source IS NOT NULL""",
        (market_id,),
    ).fetchall()

    if not rows:
        return None, "no_ohlcv_source"

    matched_ids: set[str] = set()
    for r in rows:
        src_val = r["src"]
        matches = conn.execute(
            """SELECT id FROM data_sources
               WHERE (id = ? OR name = ?) AND kind = 'exchange'""",
            (src_val, src_val),
        ).fetchall()
        for m in matches:
            matched_ids.add(m["id"])

    if len(matched_ids) == 0:
        return None, "ohlcv_source_not_in_data_sources"
    if len(matched_ids) == 1:
        return next(iter(matched_ids)), "via_unique_ohlcv_source"
    return None, f"multiple_ohlcv_sources:{','.join(sorted(matched_ids))}"


def _resolve_via_exchange_join(conn: sqlite3.Connection, market_id: str) -> tuple[str | None, str]:
    row = conn.execute(
        """SELECT ds.id AS source_id
           FROM markets m
           JOIN exchanges e ON e.id = m.exchange_id
           JOIN data_sources ds ON ds.name = e.ccxt_id
           WHERE m.id = ?
             AND ds.kind = 'exchange'
           LIMIT 1""",
        (market_id,),
    ).fetchone()
    if row:
        return row["source_id"], "via_exchange_ccxt_id_matches_ds_name"
    return None, "no_matching_data_source_for_exchange"


def resolve_gap_source(conn: sqlite3.Connection, market_id: str) -> tuple[str | None, str]:
    sid, reason = _resolve_via_ohlcv_source(conn, market_id)
    if reason.startswith("multiple_ohlcv_sources"):
        return None, reason
    if sid is not None:
        return sid, reason
    sid2, reason2 = _resolve_via_exchange_join(conn, market_id)
    if sid2 is not None:
        return sid2, reason2
    return None, f"unresolved:{reason}|{reason2}"


def find_gaps(
    conn: sqlite3.Connection,
    *,
    market_id: str,
    timeframe: str,
) -> list[dict[str, Any]]:
    interval_sec = TIMEFRAME_SECONDS.get(timeframe)
    if interval_sec is None:
        return []

    rows = conn.execute(
        """SELECT ts_utc FROM ohlcv
           WHERE market_id = ? AND timeframe = ?
           ORDER BY ts_utc ASC""",
        (market_id, timeframe),
    ).fetchall()
    if not rows:
        return []

    start_dt = _parse_iso(_norm_ts(rows[0]["ts_utc"]))
    end_dt = _parse_iso(_norm_ts(rows[-1]["ts_utc"]))

    present = {_norm_ts(r["ts_utc"]) for r in rows}

    expected_dt = start_dt
    missing: list[datetime] = []
    while expected_dt <= end_dt:
        iso = expected_dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        if iso not in present:
            missing.append(expected_dt)
        expected_dt = expected_dt + timedelta(seconds=interval_sec)

    gaps: list[dict[str, Any]] = []
    if not missing:
        return gaps

    run_start = missing[0]
    prev = missing[0]
    for dt in missing[1:]:
        if (dt - prev).total_seconds() == interval_sec:
            prev = dt
        else:
            run_len = int((prev - run_start).total_seconds() / interval_sec) + 1
            if run_len >= GAP_MIN_CANDLES:
                gaps.append({
                    "gap_start_ts": run_start.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                    "gap_end_ts": prev.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                    "missing_count": run_len,
                })
            run_start = dt
            prev = dt
    run_len = int((prev - run_start).total_seconds() / interval_sec) + 1
    if run_len >= GAP_MIN_CANDLES:
        gaps.append({
            "gap_start_ts": run_start.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            "gap_end_ts": prev.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            "missing_count": run_len,
        })
    return gaps


def detect_and_persist_gaps(
    conn: sqlite3.Connection,
    *,
    market_id: str,
    timeframe: str,
) -> dict:
    from uuid import uuid4
    from radar.quality.repositories.data_quality_repo import DataQualityRepo

    gaps = find_gaps(conn, market_id=market_id, timeframe=timeframe)
    if not gaps:
        return {"gaps_found": 0, "persisted_in_data_gaps": 0, "reported_in_data_quality": 0}

    source_id, source_reason = resolve_gap_source(conn, market_id)

    dq = DataQualityRepo(conn)
    now = _now_utc()

    if source_id is None:
        dq.write(
            source_id=f"unknown:{market_id}",
            metric="missing_candles_unattributed",
            value=float(sum(g["missing_count"] for g in gaps)),
            notes=json.dumps({
                "market_id": market_id,
                "timeframe": timeframe,
                "reason": source_reason,
                "gaps": gaps,
            }, ensure_ascii=False),
        )
        return {
            "gaps_found": len(gaps),
            "persisted_in_data_gaps": 0,
            "reported_in_data_quality": len(gaps),
            "source_id": None,
            "source_reason": source_reason,
        }

    persisted = 0
    for g in gaps:
        existing = conn.execute(
            """SELECT 1 FROM data_gaps
               WHERE source_id = ? AND market_id = ?
                 AND timeframe = ? AND gap_start_ts = ?
               LIMIT 1""",
            (source_id, market_id, timeframe, g["gap_start_ts"]),
        ).fetchone()
        if existing:
            continue
        conn.execute(
            """INSERT INTO data_gaps
               (id, source_id, market_id, timeframe,
                gap_start_ts, gap_end_ts, detected_at)
               VALUES (?,?,?,?,?,?,?)""",
            (
                str(uuid4()),
                source_id,
                market_id,
                timeframe,
                g["gap_start_ts"],
                g["gap_end_ts"],
                now,
            ),
        )
        persisted += 1

    dq.write(
        source_id=source_id,
        metric="missing_candles",
        value=float(sum(g["missing_count"] for g in gaps)),
        notes=json.dumps({
            "market_id": market_id,
            "timeframe": timeframe,
            "gaps": gaps,
        }, ensure_ascii=False),
    )

    return {
        "gaps_found": len(gaps),
        "persisted_in_data_gaps": persisted,
        "reported_in_data_quality": len(gaps),
        "source_id": source_id,
        "source_reason": source_reason,
    }
