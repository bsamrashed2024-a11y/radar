"""Spoofing Detector — المكوّن 3.

مؤشر احتمالي. لا إثبات.
- baseline يستثني اللقطة الحالية.
- يتطلب ≥ 5 لقطات تاريخية.
- يتطلب لقطتين (الحالية + لقطة تالية).
- يفحص trades لتفسير الاختفاء.
"""
from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from typing import Any

SPOOF_BASELINE_SNAPSHOTS = 30
SPOOF_BASELINE_WINDOW_SEC = 86400
SPOOF_MIN_SNAPSHOTS = 5
SPOOF_MAX_GAP_SEC = 60
SPOOF_WALL_RATIO_CAP = 3.0


@dataclass
class SpoofResult:
    score: float | None
    wall_size: float | None
    wall_ratio: float | None
    factor: float | None
    trade_confirmed: bool | None
    insufficient_trade_data: bool
    reason: str


def _parse_iso(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)


def _wall_max(bid: float | None, ask: float | None) -> float:
    return max(bid or 0.0, ask or 0.0)


def detect_spoofing(
    conn: sqlite3.Connection,
    *,
    market_id: str,
    current_snapshot_ts: str,
    next_snapshot_ts: str | None = None,
) -> SpoofResult:
    """يفحص لقطة (الحالية) ولقطة تالية (إن وُجدت) لتحديد اختفاء الجدار.

    baseline: اللقطات التاريخية قبل current_snapshot_ts.
    """
    cur_row = conn.execute(
        """SELECT ts_utc, bid_depth, ask_depth
           FROM orderbook_snapshots
           WHERE market_id = ? AND ts_utc = ?""",
        (market_id, current_snapshot_ts),
    ).fetchone()
    if cur_row is None:
        return SpoofResult(None, None, None, None, None, True,
                           "current_snapshot_missing")

    cur_wall = _wall_max(cur_row["bid_depth"], cur_row["ask_depth"])

    # baseline: لقطات قبل current (ولا تشمل current)
    cur_dt = _parse_iso(current_snapshot_ts)
    baseline_start = (cur_dt - timedelta(seconds=SPOOF_BASELINE_WINDOW_SEC)).strftime(
        "%Y-%m-%dT%H:%M:%S.%fZ"
    )

    hist_rows = conn.execute(
        """SELECT bid_depth, ask_depth
           FROM orderbook_snapshots
           WHERE market_id = ?
             AND ts_utc >= ?
             AND ts_utc < ?
           ORDER BY ts_utc DESC
           LIMIT ?""",
        (market_id, baseline_start, current_snapshot_ts, SPOOF_BASELINE_SNAPSHOTS),
    ).fetchall()

    if len(hist_rows) < SPOOF_MIN_SNAPSHOTS:
        return SpoofResult(None, cur_wall, None, None, None, True,
                           f"insufficient_baseline:{len(hist_rows)}<{SPOOF_MIN_SNAPSHOTS}")

    hist_walls = [_wall_max(r["bid_depth"], r["ask_depth"]) for r in hist_rows]
    avg_wall = sum(hist_walls) / len(hist_walls) if hist_walls else 0.0
    if avg_wall <= 0:
        return SpoofResult(None, cur_wall, None, None, None, True,
                           "baseline_avg_wall_zero")

    wall_ratio = cur_wall / avg_wall
    base_score = min(1.0, wall_ratio / SPOOF_WALL_RATIO_CAP)

    # هل اختفى الجدار في اللقطة التالية؟
    if next_snapshot_ts is None:
        # نبحث عن أول لقطة تالية خلال SPOOF_MAX_GAP_SEC
        next_row = conn.execute(
            """SELECT ts_utc, bid_depth, ask_depth
               FROM orderbook_snapshots
               WHERE market_id = ?
                 AND ts_utc > ?
               ORDER BY ts_utc ASC
               LIMIT 1""",
            (market_id, current_snapshot_ts),
        ).fetchone()
    else:
        next_row = conn.execute(
            """SELECT ts_utc, bid_depth, ask_depth
               FROM orderbook_snapshots
               WHERE market_id = ? AND ts_utc = ?""",
            (market_id, next_snapshot_ts),
        ).fetchone()

    if next_row is None:
        return SpoofResult(None, cur_wall, wall_ratio, None, None, True,
                           "no_next_snapshot")

    next_dt = _parse_iso(next_row["ts_utc"])
    gap_sec = (next_dt - cur_dt).total_seconds()
    if gap_sec > SPOOF_MAX_GAP_SEC:
        return SpoofResult(None, cur_wall, wall_ratio, None, None, True,
                           f"next_snapshot_too_far:{gap_sec:.0f}s")

    next_wall = _wall_max(next_row["bid_depth"], next_row["ask_depth"])
    disappeared = next_wall < cur_wall * 0.5  # اختفاء = انخفاض ≥ 50%

    if not disappeared:
        # الجدار لم يختفِ → 0.0
        return SpoofResult(0.0, cur_wall, wall_ratio, 0.0, None, False,
                           "wall_did_not_disappear")

    # الجدار اختفى → نحتاج فحص trades لتفسير الاختفاء
    window_start = cur_dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    window_end = next_dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    trade_rows = conn.execute(
        """SELECT 1 FROM trades
           WHERE market_id = ?
             AND ts_utc >= ?
             AND ts_utc <= ?""",
        (market_id, window_start, window_end),
    ).fetchall()

    if not trade_rows:
        return SpoofResult(None, cur_wall, wall_ratio, None, None, True,
                           "no_trades_in_window")

    # trade_confirmed: توجد صفقات — لكن هل تفسر الاختفاء؟
    # تبسيط أولي: وجود صفقات = "قد تفسر" → None (لا درجة)
    # نحتاج معايير أدق لاحقًا.
    return SpoofResult(None, cur_wall, wall_ratio, None, True, False,
                       "trades_present_but_unverified")


def persist_spoof_result(
    conn: sqlite3.Connection,
    *,
    source_id: str,
    market_id: str,
    result: SpoofResult,
    snapshot_ts: str,
) -> None:
    from radar.quality.repositories.data_quality_repo import DataQualityRepo

    # نكتب أيضًا في liquidity_metrics إذا كانت الدرجة معروفة
    if result.score is not None:
        conn.execute(
            """INSERT OR REPLACE INTO liquidity_metrics
               (id, market_id, ts_utc, spoofing_score)
               VALUES (?,?,?,?)""",
            (
                f"spoof-{market_id}-{snapshot_ts}",
                market_id,
                snapshot_ts,
                result.score,
            ),
        )

    repo = DataQualityRepo(conn)
    repo.write(
        source_id=source_id,
        metric="spoofing_flag",
        value=result.score,
        notes=json.dumps({
            "market_id": market_id,
            "snapshot_ts": snapshot_ts,
            "wall_size": result.wall_size,
            "wall_ratio": result.wall_ratio,
            "factor": result.factor,
            "trade_confirmed": result.trade_confirmed,
            "insufficient_trade_data": result.insufficient_trade_data,
            "reason": result.reason,
        }, ensure_ascii=False),
    )
