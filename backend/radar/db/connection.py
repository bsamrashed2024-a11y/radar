"""فتح اتصال SQLite مع PRAGMA foreign_keys=ON لكل اتصال."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parents[3] / "radar.db"


def open_connection(db_path: str | Path | None = None) -> sqlite3.Connection:
    path = Path(db_path) if db_path else DEFAULT_DB_PATH
    conn = sqlite3.connect(str(path), timeout=30, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    # ملاحظة: PRAGMA journal_mode = WAL يُطبَّق مرة واحدة فقط في migrations.py
    # (لا نكرره لكل اتصال لأنه قد يفشل داخل معاملة).
    return conn


@contextmanager
def transaction(conn: sqlite3.Connection, immediate: bool = False):
    """معاملة ذرية. immediate=True يستخدم BEGIN IMMEDIATE لسلسلة التدقيق."""
    conn.execute("BEGIN IMMEDIATE;" if immediate else "BEGIN;")
    try:
        yield conn
        conn.execute("COMMIT;")
    except Exception:
        conn.execute("ROLLBACK;")
        raise
