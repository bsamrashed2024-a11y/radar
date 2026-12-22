from radar.db.repositories.base import BaseRepository, now_utc


class CoinsRepo(BaseRepository):
    table = "coins"

    def insert(self, *, id, symbol, name=None, slug=None,
               is_wrapped=0, wrapped_of_coin_id=None,
               categories_json=None):
        now = now_utc()
        self.conn.execute(
            """INSERT INTO coins
               (id, symbol, name, slug, is_wrapped, wrapped_of_coin_id,
                categories_json, created_at, updated_at)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (id, symbol, name, slug, is_wrapped, wrapped_of_coin_id,
             categories_json, now, now),
        )
        return id

    def find_by_id(self, coin_id):
        return self.conn.execute(
            "SELECT * FROM coins WHERE id = ?", (coin_id,)
        ).fetchone()

    def find_by_symbol(self, symbol):
        return self.conn.execute(
            "SELECT * FROM coins WHERE symbol = ? ORDER BY created_at", (symbol,)
        ).fetchall()


_EMPTY = ""


class CoinIdentifiersRepo(BaseRepository):
    """تطبيع None → '' لضمان UNIQUE(source, external_id, platform, network)
    فعّال حتى مع platform/network غير المعروفة."""

    table = "coin_identifiers"

    @staticmethod
    def _norm(v):
        return _EMPTY if v is None else v

    def insert(self, *, id, coin_id, source, external_id,
               platform=None, network=None, contract_addr=None,
               is_primary=0):
        self.conn.execute(
            """INSERT INTO coin_identifiers
               (id, coin_id, source, platform, external_id, network,
                contract_addr, is_primary, created_at)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (id, coin_id, source,
             self._norm(platform), external_id, self._norm(network),
             contract_addr, is_primary, now_utc()),
        )
        return id
