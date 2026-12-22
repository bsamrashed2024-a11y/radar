"""تقليم البيانات القديمة مع تجميع فعلي — كل قسم داخل معاملة واحدة."""
from datetime import datetime, timezone, timedelta
from radar.db.connection import transaction


def _parse_iso(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)


def _hour_key(ts: str) -> str:
    return ts[:13] + ":00:00.000Z"


def _day_key(ts: str) -> str:
    return ts[:10]


def prune(conn, *, now_utc: str, dry_run: bool = False) -> dict:
    now = _parse_iso(now_utc)
    if now > datetime.now(timezone.utc) + timedelta(minutes=1):
        raise ValueError("now_utc is in the future — refusing to prune")

    def cutoff(days: int = 0, hours: int = 0) -> str:
        return (now - timedelta(days=days, hours=hours)).strftime(
            "%Y-%m-%dT%H:%M:%S.000Z"
        )

    report = {"pruned": {}, "summarized": {}, "skipped": {}, "dry_run": dry_run}

    # ── 1) tickers → tickers_1h_summary ─────────────────────
    t_cut = cutoff(days=7)
    if not dry_run:
        with transaction(conn, immediate=True):
            rows = conn.execute(
                """SELECT market_id, ts_utc, last
                   FROM tickers WHERE ts_utc < ?
                   ORDER BY market_id, ts_utc ASC""",
                (t_cut,),
            ).fetchall()

            groups: dict[tuple[str, str], dict] = {}
            skipped_null = 0
            for r in rows:
                price = r["last"]
                if price is None:
                    skipped_null += 1
                    continue
                key = (r["market_id"], _hour_key(r["ts_utc"]))
                ts = r["ts_utc"]
                g = groups.get(key)
                if g is None:
                    groups[key] = {
                        "first_ts": ts, "first_price": price,
                        "last_ts": ts,  "last_price": price,
                        "high": price,  "low": price,
                    }
                else:
                    if ts < g["first_ts"]:
                        g["first_ts"], g["first_price"] = ts, price
                    if ts > g["last_ts"]:
                        g["last_ts"], g["last_price"] = ts, price
                    if price > g["high"]:
                        g["high"] = price
                    if price < g["low"]:
                        g["low"] = price

            for (mid, hour), g in groups.items():
                existing = conn.execute(
                    """SELECT open, high, low, close, first_ts, last_ts
                       FROM tickers_1h_summary WHERE market_id=? AND hour_utc=?""",
                    (mid, hour),
                ).fetchone()

                if existing is None:
                    conn.execute(
                        """INSERT INTO tickers_1h_summary
                           (market_id, hour_utc, open, high, low, close, volume,
                            first_ts, last_ts)
                           VALUES (?,?,?,?,?,?,?,?,?)""",
                        (mid, hour, g["first_price"], g["high"], g["low"],
                         g["last_price"], None, g["first_ts"], g["last_ts"]),
                    )
                else:
                    old_first = existing["first_ts"]
                    old_open = existing["open"]
                    if old_first is None or g["first_ts"] < old_first:
                        new_first_ts, new_open = g["first_ts"], g["first_price"]
                    else:
                        new_first_ts, new_open = old_first, old_open

                    old_last = existing["last_ts"]
                    old_close = existing["close"]
                    if old_last is None or g["last_ts"] > old_last:
                        new_last_ts, new_close = g["last_ts"], g["last_price"]
                    else:
                        new_last_ts, new_close = old_last, old_close

                    old_high = existing["high"]
                    old_low = existing["low"]
                    new_high = max(
                        old_high if old_high is not None else g["high"], g["high"]
                    )
                    new_low = min(
                        old_low if old_low is not None else g["low"], g["low"]
                    )

                    conn.execute(
                        """UPDATE tickers_1h_summary
                           SET open=?, high=?, low=?, close=?,
                               first_ts=?, last_ts=?
                           WHERE market_id=? AND hour_utc=?""",
                        (new_open, new_high, new_low, new_close,
                         new_first_ts, new_last_ts, mid, hour),
                    )

            conn.execute("DELETE FROM tickers WHERE ts_utc < ?", (t_cut,))
        report["summarized"]["tickers_1h_summary"] = len(rows) - skipped_null
        report["pruned"]["tickers"] = len(rows)
        report["skipped"]["tickers_null_price"] = skipped_null
    else:
        agg = conn.execute(
            """SELECT
                 COUNT(*) AS total,
                 COALESCE(SUM(CASE WHEN last IS NOT NULL THEN 1 ELSE 0 END), 0) AS valid,
                 COALESCE(SUM(CASE WHEN last IS NULL     THEN 1 ELSE 0 END), 0) AS skipped
               FROM tickers WHERE ts_utc < ?""",
            (t_cut,),
        ).fetchone()
        report["summarized"]["tickers_1h_summary"] = agg["valid"]
        report["pruned"]["tickers"] = agg["total"]
        report["skipped"]["tickers_null_price"] = agg["skipped"]

    # ── 2) ohlcv 1m/5m/15m/30m ─────────────────────────────
    for tf, days in [("1m", 30), ("5m", 90), ("15m", 90), ("30m", 90)]:
        c = cutoff(days=days)
        if not dry_run:
            with transaction(conn, immediate=True):
                count = conn.execute(
                    "SELECT COUNT(*) FROM ohlcv WHERE timeframe=? AND ts_utc < ?",
                    (tf, c),
                ).fetchone()[0]
                if count:
                    conn.execute(
                        "DELETE FROM ohlcv WHERE timeframe=? AND ts_utc < ?",
                        (tf, c),
                    )
            report["pruned"][f"ohlcv_{tf}"] = count
        else:
            n = conn.execute(
                "SELECT COUNT(*) FROM ohlcv WHERE timeframe=? AND ts_utc < ?",
                (tf, c),
            ).fetchone()[0]
            report["pruned"][f"ohlcv_{tf}"] = n

    # ── 3) orderbook_snapshots → orderbook_1h_summary ──────
    ob_cut = cutoff(hours=24)
    if not dry_run:
        with transaction(conn, immediate=True):
            ob_rows = conn.execute(
                """SELECT market_id, ts_utc, imbalance, bid_depth, ask_depth
                   FROM orderbook_snapshots WHERE ts_utc < ?
                   ORDER BY market_id, ts_utc ASC""",
                (ob_cut,),
            ).fetchall()

            groups = {}
            for r in ob_rows:
                key = (r["market_id"], _hour_key(r["ts_utc"]))
                g = groups.setdefault(key, {
                    "imbalance_sum": 0.0, "imbalance_count": 0, "max_wall": 0.0,
                })
                if r["imbalance"] is not None:
                    g["imbalance_sum"] += r["imbalance"]
                    g["imbalance_count"] += 1
                wall = max(r["bid_depth"] or 0, r["ask_depth"] or 0)
                if wall > g["max_wall"]:
                    g["max_wall"] = wall

            for (mid, hour), g in groups.items():
                existing = conn.execute(
                    """SELECT avg_imbalance_sum, avg_imbalance_count, max_wall_size
                       FROM orderbook_1h_summary WHERE market_id=? AND hour_utc=?""",
                    (mid, hour),
                ).fetchone()
                if existing is None:
                    avg = (g["imbalance_sum"] / g["imbalance_count"]
                           if g["imbalance_count"] else None)
                    conn.execute(
                        """INSERT INTO orderbook_1h_summary
                           (market_id, hour_utc, avg_imbalance, max_wall_size,
                            avg_imbalance_sum, avg_imbalance_count)
                           VALUES (?,?,?,?,?,?)""",
                        (mid, hour, avg, g["max_wall"],
                         g["imbalance_sum"], g["imbalance_count"]),
                    )
                else:
                    new_sum = existing["avg_imbalance_sum"] + g["imbalance_sum"]
                    new_count = existing["avg_imbalance_count"] + g["imbalance_count"]
                    new_avg = new_sum / new_count if new_count else None
                    old_wall = existing["max_wall_size"]
                    new_wall = max(
                        old_wall if old_wall is not None else g["max_wall"],
                        g["max_wall"],
                    )
                    conn.execute(
                        """UPDATE orderbook_1h_summary
                           SET avg_imbalance=?, max_wall_size=?,
                               avg_imbalance_sum=?, avg_imbalance_count=?
                           WHERE market_id=? AND hour_utc=?""",
                        (new_avg, new_wall, new_sum, new_count, mid, hour),
                    )

            conn.execute(
                "DELETE FROM orderbook_snapshots WHERE ts_utc < ?", (ob_cut,)
            )
        report["summarized"]["orderbook_1h_summary"] = len(ob_rows)
        report["pruned"]["orderbook_snapshots"] = len(ob_rows)
    else:
        n = conn.execute(
            "SELECT COUNT(*) FROM orderbook_snapshots WHERE ts_utc < ?", (ob_cut,)
        ).fetchone()[0]
        report["summarized"]["orderbook_1h_summary"] = n
        report["pruned"]["orderbook_snapshots"] = n

    # ── 4) whale_transactions → whale_daily_summary ────────
    w_cut = cutoff(days=365)
    if not dry_run:
        with transaction(conn, immediate=True):
            w_rows = conn.execute(
                """SELECT coin_id, ts_utc, usd_value,
                          is_exchange_inflow, is_exchange_outflow
                   FROM whale_transactions WHERE ts_utc < ?""",
                (w_cut,),
            ).fetchall()
            for r in w_rows:
                day = _day_key(r["ts_utc"])
                inflow = (r["usd_value"] or 0) if r["is_exchange_inflow"] else 0
                outflow = (r["usd_value"] or 0) if r["is_exchange_outflow"] else 0
                existing = conn.execute(
                    """SELECT inflow_usd, outflow_usd, net_usd, tx_count
                       FROM whale_daily_summary WHERE coin_id=? AND day_utc=?""",
                    (r["coin_id"], day),
                ).fetchone()
                if existing:
                    conn.execute(
                        """UPDATE whale_daily_summary
                           SET inflow_usd=?, outflow_usd=?, net_usd=?, tx_count=?
                           WHERE coin_id=? AND day_utc=?""",
                        (existing["inflow_usd"] + inflow,
                         existing["outflow_usd"] + outflow,
                         existing["net_usd"] + (inflow - outflow),
                         existing["tx_count"] + 1,
                         r["coin_id"], day),
                    )
                else:
                    conn.execute(
                        """INSERT INTO whale_daily_summary
                           (coin_id, day_utc, inflow_usd, outflow_usd, net_usd, tx_count)
                           VALUES (?,?,?,?,?,?)""",
                        (r["coin_id"], day, inflow, outflow, inflow - outflow, 1),
                    )
            conn.execute("DELETE FROM whale_transactions WHERE ts_utc < ?", (w_cut,))
        report["summarized"]["whale_daily_summary"] = len(w_rows)
        report["pruned"]["whale_transactions"] = len(w_rows)
    else:
        n = conn.execute(
            "SELECT COUNT(*) FROM whale_transactions WHERE ts_utc < ?", (w_cut,)
        ).fetchone()[0]
        report["summarized"]["whale_daily_summary"] = n
        report["pruned"]["whale_transactions"] = n

    # ── 5) messages ────────────────────────────────────────
    m_cut = cutoff(days=182)
    if not dry_run:
        with transaction(conn, immediate=True):
            old_msg_ids = [r[0] for r in conn.execute(
                "SELECT id FROM messages WHERE ts_utc < ?", (m_cut,)
            ).fetchall()]
            if old_msg_ids:
                conn.executemany(
                    "DELETE FROM message_evidence_refs WHERE message_id = ?",
                    [(mid,) for mid in old_msg_ids],
                )
                conn.executemany(
                    "DELETE FROM messages WHERE id = ?",
                    [(mid,) for mid in old_msg_ids],
                )
        report["pruned"]["messages"] = len(old_msg_ids)
    else:
        n = conn.execute(
            "SELECT COUNT(*) FROM messages WHERE ts_utc < ?", (m_cut,)
        ).fetchone()[0]
        report["pruned"]["messages"] = n

    return report
