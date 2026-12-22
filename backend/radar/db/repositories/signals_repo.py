from radar.db.repositories.base import BaseRepository


class SignalsRepo(BaseRepository):
    table = "signals"

    def insert(self, *, id, analysis_run_id, coin_id, market_id,
               strategy_id, ts_utc, direction, score, confidence,
               rationale=None, invalidation_level=None,
               targets_json=None, evidence_ids_json=None):
        self.conn.execute(
            """INSERT INTO signals
               (id, analysis_run_id, coin_id, market_id, strategy_id,
                ts_utc, direction, score, confidence, rationale,
                invalidation_level, targets_json, evidence_ids_json)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (id, analysis_run_id, coin_id, market_id, strategy_id,
             ts_utc, direction, score, confidence, rationale,
             invalidation_level, targets_json, evidence_ids_json),
        )
        return id
