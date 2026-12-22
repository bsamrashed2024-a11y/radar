from radar.db.repositories.base import BaseRepository


class OhlcvRepo(BaseRepository):
    table = "ohlcv"

    def insert(self, *, market_id, timeframe, ts_utc,
               open, high, low, close, volume, source=None):
        self.conn.execute(
            """INSERT INTO ohlcv
               (market_id, timeframe, ts_utc, open, high, low, close,
                volume, source)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (market_id, timeframe, ts_utc, open, high, low, close,
             volume, source),
        )

    def latest(self, market_id, timeframe, limit=5):
        return self.conn.execute(
            """SELECT * FROM ohlcv
               WHERE market_id=? AND timeframe=?
               ORDER BY ts_utc DESC LIMIT ?""",
            (market_id, timeframe, limit),
        ).fetchall()
