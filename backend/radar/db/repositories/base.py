"""أساس Repository: CRUD محمول، بلا SQL خاص."""
import sqlite3
from datetime import datetime, timezone


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


class BaseRepository:
    table: str = ""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def exists(self, row_id: str) -> bool:
        row = self.conn.execute(
            f"SELECT 1 FROM {self.table} WHERE id = ? LIMIT 1", (row_id,)
        ).fetchone()
        return row is not None
