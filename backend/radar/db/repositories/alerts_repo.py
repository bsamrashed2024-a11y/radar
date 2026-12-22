from datetime import datetime, timezone, timedelta
from radar.db.repositories.base import BaseRepository


def _parse_iso(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)


class AlertsRepo(BaseRepository):
    table = "alerts"

    def was_recently_sent(self, dedup_key: str, window_sec: int, now_iso: str) -> bool:
        if window_sec <= 0:
            return False
        now = _parse_iso(now_iso)
        cutoff = now - timedelta(seconds=window_sec)
        rows = self.conn.execute(
            "SELECT ts_utc FROM alerts WHERE dedup_key = ?", (dedup_key,)
        ).fetchall()
        for r in rows:
            try:
                if _parse_iso(r["ts_utc"]) >= cutoff:
                    return True
            except Exception:
                continue
        return False

    def insert(self, *, id, rule_id, coin_id, signal_id, ts_utc,
               alert_type, severity=None, title=None, body=None,
               dedup_key=None):
        self.conn.execute(
            """INSERT INTO alerts
               (id, rule_id, coin_id, signal_id, ts_utc, alert_type,
                severity, title, body, dedup_key)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (id, rule_id, coin_id, signal_id, ts_utc, alert_type,
             severity, title, body, dedup_key),
        )
        return id
