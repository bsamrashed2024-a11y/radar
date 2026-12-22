"""لهجة SQL محمولة — لا PRAGMA، لا AUTOINCREMENT، لا strftime.
تُستخدم حالياً SQLite؛ PostgreSQL يُطبَّق لاحقاً عبر schema/postgres/."""
from enum import Enum


class Dialect(str, Enum):
    SQLITE = "sqlite"
    POSTGRES = "postgres"


def current_dialect() -> Dialect:
    return Dialect.SQLITE


def json_col(name: str) -> str:
    """في SQLite نخزن JSON كنص؛ في PG لاحقاً JSONB."""
    return f"{name} TEXT" if current_dialect() is Dialect.SQLITE else f"{name} JSONB"
