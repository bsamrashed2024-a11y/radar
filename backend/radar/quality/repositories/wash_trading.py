"""Wash Trading Detector — المكوّن 2.

مؤشرات احتمالية، لا إثبات. خمسة مؤشرات:
    1. size_repetition
    2. volume_spike_without_price_move
    3. bidir_symmetry (لا يُعتمد وحده)
    4. round_number_clustering
    5. off_hours_concentration
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from typing import Any

WINDOW_SEC = 3600
REFERENCE_WINDOW_SEC = 86400
MIN_TRADES_IN_WINDOW = 20
ROUND_LEVELS = [100, 1000, 10000]
ROUND_MULTIPLIERS = [1, 2, 2.5, 5, 10]
REL_TOLERANCE = 0.01
OFF_HOURS_UTC = [0, 1, 2, 3, 4, 5]
WASH_LOW = 0.30
WASH_HIGH = 0.60


@dataclass
class WashResult:
    score: float | None
    classification: str       # "normal" | "attention" | "suspected" | "insufficient_data"
    indicators: dict[str, float | None]
    ratios: dict[str, float | None]
    rejection_notes: list[str]


def _parse_iso(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def _classify(score: float | None) -> str:
    if score is None:
        return "insufficient_data"
    if score < WASH_LOW:
        return "normal"
    if score < WASH_HIGH:
        return "attention"
    return "suspected"


def is_round(size: float,
             round_levels: list[float] = ROUND_LEVELS,
             multipliers: list[float] = ROUND_MULTIPLIERS,
             rel_tolerance: float = REL_TOLERANCE) -> bool:
    """يُعيد True إذا كانت الكمية 'دائرية' ضمن السماحية."""
    if size <= 0:
        return False
    for level in round_levels:
        for m in multipliers:
            target = level * m
            if abs(size - target) / target <= rel_tolerance:
                return True
    return False


def _ind_size_repetition(sizes: list[float]) -> float | None:
    if not sizes:
        return None
    counts: dict[float, int] = {}
    for s in sizes:
        counts[s] = counts.get(s, 0) + 1
    repeated = sum(c for c in counts.values() if c >= 3)
    ratio = repeated / len(sizes)
    if ratio < 0.20:
        return 0.0
    return min(1.0, (ratio - 0.20) / 0.40)


def _ind_volume_spike(
    volume_now: float,
    volume_ref: float,
    price_change_pct: float,
) -> float | None:
    if volume_ref is None or volume_ref <= 0:
        return None
    ratio = volume_now / volume_ref
    if ratio > 3.0 and price_change_pct < 0.1:
        return min(1.0, (ratio - 3.0) / 3.0)
    return 0.0


def _ind_bidir_symmetry(buy_count: int, total: int) -> float | None:
    if total == 0:
        return None
    buy_ratio = buy_count / total
    return 1.0 - abs(buy_ratio - 0.5) * 2.0


def _ind_round_clustering(sizes: list[float]) -> float | None:
    if not sizes:
        return None
    round_count = sum(1 for s in sizes if is_round(s))
    ratio = round_count / len(sizes)
    return min(1.0, ratio / 0.50)


def _ind_off_hours(trade_timestamps: list[str]) -> float | None:
    if not trade_timestamps:
        return None
    off_count = 0
    for ts in trade_timestamps:
        dt = _parse_iso(ts)
        if dt.hour in OFF_HOURS_UTC:
            off_count += 1
    ratio = off_count / len(trade_timestamps)
    return min(1.0, ratio / 0.40)


def detect_wash_trading(
    conn: sqlite3.Connection,
    *,
    market_id: str,
    window_end_utc: str | None = None,
    window_sec: int = WINDOW_SEC,
    reference_window_sec: int = REFERENCE_WINDOW_SEC,
    min_trades: int = MIN_TRADES_IN_WINDOW,
) -> WashResult:
    """يحلل نافذة زمنية واحدة على trades."""
    end_dt = _parse_iso(window_end_utc) if window_end_utc else _now_utc()
    start_dt = end_dt - timedelta(seconds=window_sec)
    ref_start_dt = end_dt - timedelta(seconds=reference_window_sec)

    start_iso = start_dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    end_iso = end_dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    ref_start_iso = ref_start_dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")

    rows = conn.execute(
        """SELECT ts_utc, price, size, side
           FROM trades
           WHERE market_id = ?
             AND ts_utc >= ?
             AND ts_utc < ?
           ORDER BY ts_utc ASC""",
        (market_id, start_iso, end_iso),
    ).fetchall()

    if len(rows) < min_trades:
        return WashResult(
            score=None,
            classification="insufficient_data",
            indicators={},
            ratios={},
            rejection_notes=[f"fewer_than_min_trades:{len(rows)}<{min_trades}"],
        )

    sizes = [r["size"] for r in rows]
    timestamps = [r["ts_utc"] for r in rows]
    buy_count = sum(1 for r in rows if r["side"] == "buy")

    total_volume_now = sum(sizes)

    # reference volume: مجموع حجم في النافذة المرجعية
    ref_row = conn.execute(
        """SELECT COALESCE(SUM(size), 0) AS total
           FROM trades
           WHERE market_id = ?
             AND ts_utc >= ?
             AND ts_utc < ?""",
        (market_id, ref_start_iso, end_iso),
    ).fetchone()
    volume_ref_total = ref_row["total"] if ref_row else 0.0

    # المقارنة: متوسط النوافذ = volume_ref_total / عدد النوافذ المتوقعة
    ref_windows_count = max(1, reference_window_sec // window_sec)
    volume_ref = volume_ref_total / ref_windows_count

    # price_change_pct: بين أول وأول سعر في نافذة
    first_price = rows[0]["price"]
    last_price = rows[-1]["price"]
    price_change_pct = abs(last_price - first_price) / first_price * 100 if first_price > 0 else 0.0

    indicators: dict[str, float | None] = {
        "size_repetition": _ind_size_repetition(sizes),
        "volume_spike": _ind_volume_spike(total_volume_now, volume_ref, price_change_pct),
        "bidir_symmetry": _ind_bidir_symmetry(buy_count, len(rows)),
        "round_clustering": _ind_round_clustering(sizes),
        "off_hours": _ind_off_hours(timestamps),
    }

    rejection_notes: list[str] = []

    # قاعدة إلزامية: bidir_symmetry لا يُعتمد وحده
    other_max = max(
        (v for k, v in indicators.items() if k != "bidir_symmetry" and v is not None),
        default=0.0,
    )
    if indicators.get("bidir_symmetry") is not None and indicators["bidir_symmetry"] >= 0.8 and other_max < WASH_LOW:
        rejection_notes.append("bidir_symmetry_rejected_alone")
        indicators["bidir_symmetry"] = 0.0

    valid = [v for v in indicators.values() if v is not None]
    score = sum(valid) / len(valid) if valid else None

    ratios: dict[str, float | None] = {
        "buy_ratio": buy_count / len(rows),
        "round_ratio": sum(1 for s in sizes if is_round(s)) / len(sizes),
        "off_hours_ratio": sum(1 for ts in timestamps if _parse_iso(ts).hour in OFF_HOURS_UTC) / len(timestamps),
    }

    return WashResult(
        score=score,
        classification=_classify(score),
        indicators=indicators,
        ratios=ratios,
        rejection_notes=rejection_notes,
    )


def persist_wash_result(
    conn: sqlite3.Connection,
    *,
    source_id: str,
    market_id: str,
    result: WashResult,
) -> None:
    import json
    from radar.quality.repositories.data_quality_repo import DataQualityRepo
    repo = DataQualityRepo(conn)

    repo.write(
        source_id=source_id,
        metric="wash_trading_score",
        value=result.score,
        notes=json.dumps({
            "market_id": market_id,
            "classification": result.classification,
            "indicators": result.indicators,
            "ratios": result.ratios,
            "rejection_notes": result.rejection_notes,
        }, ensure_ascii=False),
    )
