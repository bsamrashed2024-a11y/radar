"""تطبيق ترحيلات مرقمة — يستخدم sqlite3.complete_statement.
   ملاحظة: هذا الملف خاص بترحيلات SQLite. PostgreSQL سيكون له ملف مستقل
   عند الترحيل (لأن sqlite3.complete_statement وPRAGMA خاصة بـ SQLite)."""
import re
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

from radar.db.connection import open_connection
from radar.db.dialect import current_dialect, Dialect

SCHEMA_DIR = Path(__file__).parent / "schema"
MIGRATION_RE = re.compile(r"^(\d+)_.*\.sql$")


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def _dialect_dir() -> Path:
    d = current_dialect()
    return SCHEMA_DIR / ("sqlite" if d is Dialect.SQLITE else "postgres")


def _discover_migrations() -> list[tuple[int, Path]]:
    """يكتشف الترحيلات ويرفض تكرار رقم الترحيل."""
    seen: dict[int, Path] = {}
    for p in sorted(_dialect_dir().glob("*.sql")):
        m = MIGRATION_RE.match(p.name)
        if not m:
            continue
        version = int(m.group(1))
        if version in seen:
            raise ValueError(
                f"duplicate migration version {version}: "
                f"{seen[version].name} and {p.name}"
            )
        seen[version] = p
    return sorted(seen.items(), key=lambda kv: kv[0])


def _ensure_schema_version_table(conn) -> None:
       conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS schema_version (
             version INTEGER PRIMARY KEY,
             applied_at TEXT NOT NULL,
             description TEXT
           );"""
    )


def _applied_versions(conn) -> set[int]:
    rows = conn.execute("SELECT version FROM schema_version").fetchall()
    return {r[0] for r in rows}


def _split_sql_statements(sql: str) -> list[str]:
    statements: list[str] = []
    buffer = ""
    for line in sql.splitlines(keepends=True):
        buffer += line
        if sqlite3.complete_statement(buffer):
            stmt = buffer.strip()
            if stmt:
                statements.append(stmt)
            buffer = ""
    tail = buffer.strip()
    if tail:
        statements.append(tail)
    return statements


def _apply_one(conn: sqlite3.Connection, version: int, path: Path) -> None:
    sql = path.read_text(encoding="utf-8")
    statements = _split_sql_statements(sql)
    conn.execute("BEGIN;")
    try:
        for stmt in statements:
            conn.execute(stmt)
        conn.execute(
            "INSERT INTO schema_version(version, applied_at, description) VALUES (?,?,?)",
            (version, _now_utc(), path.name),
        )
        conn.execute("COMMIT;")
    except Exception:
        conn.execute("ROLLBACK;")
        raise


def apply_migrations(conn: sqlite3.Connection) -> list[int]:
    _ensure_schema_version_table(conn)
    already = _applied_versions(conn)
    applied_now: list[int] = []
    for version, path in _discover_migrations():
        if version in already:
            continue
        _apply_one(conn, version, path)
        applied_now.append(version)
    return applied_now


def reset_and_apply(db_path: str) -> list[int]:
    p = Path(db_path)
    if p.exists():
        p.unlink()
    for suffix in ("-wal", "-shm"):
        s = Path(str(p) + suffix)
        if s.exists():
            s.unlink()
    conn = open_connection(db_path)
    try:
        return apply_migrations(conn)
    finally:
        conn.close()
