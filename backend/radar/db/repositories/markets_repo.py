from radar.db.repositories.base import BaseRepository, now_utc


class MarketsRepo(BaseRepository):
    table = "markets"

    def insert(self, *, id, exchange_id, base_coin_id, quote_coin_id,
               symbol, market_type, settle_coin_id=None, expiry_utc=None,
               contract_type=None, is_linear=None, is_inverse=None, active=1):
        self.conn.execute(
            """INSERT INTO markets
               (id, exchange_id, base_coin_id, quote_coin_id, symbol,
                market_type, settle_coin_id, expiry_utc, contract_type,
                is_linear, is_inverse, active, created_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (id, exchange_id, base_coin_id, quote_coin_id, symbol,
             market_type, settle_coin_id, expiry_utc, contract_type,
             is_linear, is_inverse, active, now_utc()),
        )
        return id

    def find_by_id(self, market_id):
        return self.conn.execute(
            "SELECT * FROM markets WHERE id = ?", (market_id,)
        ).fetchone()


class MarketPairsRepo(BaseRepository):
    table = "market_pairs"

    def insert(self, *, id, base_coin_id, quote_coin_id, canonical_name):
        self.conn.execute(
            """INSERT INTO market_pairs
               (id, base_coin_id, quote_coin_id, canonical_name, created_at)
               VALUES (?,?,?,?,?)""",
            (id, base_coin_id, quote_coin_id, canonical_name, now_utc()),
        )
        return id

    def link_market(self, *, pair_id, market_id):
        self.conn.execute(
            "INSERT INTO market_pair_links(pair_id, market_id) VALUES (?,?)",
            (pair_id, market_id),
        )
