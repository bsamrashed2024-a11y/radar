import asyncio
from decimal import Decimal
from types import SimpleNamespace

import httpx
import pytest

from radar.db.migrations import reset_and_apply
from radar.db.connection import open_connection
from radar.b01.writer import B01ObservationWriter
from radar.b01.binance_usdm_derivatives import (
    BinanceUSDMDerivativesAdapter,
    BinanceLiquidationRecord,
    parse_global_long_short,
    parse_open_interest_history,
)
from radar.b01.derivatives import OpenInterestObservation
from radar.b01.binance_usdm_service import BinanceUSDMDerivativesCollector


def _seed_derivatives_market(conn):
    now = "2026-12-27T00:00:00.000Z"
    conn.execute(
        "INSERT INTO exchanges(id,ccxt_id,display_name,created_at) VALUES('binance','binance','Binance',?)",
        (now,),
    )
    conn.execute("INSERT INTO data_sources(id,name,kind) VALUES('binance','Binance exchange','exchange')")
    conn.execute("INSERT INTO source_status(source_id,status,updated_at) VALUES('binance','ok',?)", (now,))
    conn.execute("INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('btc','BTC','Bitcoin',?,?)", (now,now))
    conn.execute("INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('usdt','USDT','Tether',?,?)", (now,now))
    conn.execute(
        """INSERT INTO markets(id,exchange_id,base_coin_id,quote_coin_id,symbol,market_type,created_at)
           VALUES('market-1','binance','btc','usdt','BTC/USDT','swap',?)""",
        (now,),
    )


@pytest.fixture
def collector_db(tmp_path):
    path = tmp_path / "collector.db"
    reset_and_apply(str(path))
    conn = open_connection(path)
    _seed_derivatives_market(conn)
    yield conn
    conn.close()


@pytest.mark.asyncio
async def test_collector_persists_public_rest_metrics_as_partial_and_unverified(collector_db):
    def handler(request):
        path = request.url.path
        if path.endswith("/fundingInfo"):
            return httpx.Response(200, json=[])
        if path.endswith("/fundingRate"):
            return httpx.Response(200, json=[{
                "symbol": "BTCUSDT", "fundingRate": "0.0001",
                "fundingTime": 1_700_000_000_000, "markPrice": "65000",
                "rateType": "Regular",
            }])
        if path.endswith("/openInterest"):
            return httpx.Response(200, json={
                "symbol": "BTCUSDT", "openInterest": "123.4", "time": 1_700_000_000_100,
            })
        if path.endswith("/openInterestHist"):
            return httpx.Response(200, json=[{
                "symbol": "BTCUSDT", "sumOpenInterest": "200.5",
                "sumOpenInterestValue": "13000000", "timestamp": 1_700_000_000_200,
            }])
        if path.endswith("/globalLongShortAccountRatio"):
            return httpx.Response(200, json=[{
                "symbol": "BTCUSDT", "longShortRatio": "1.5",
                "longAccount": "0.6", "shortAccount": "0.4",
                "timestamp": 1_700_000_000_300,
            }])
        return httpx.Response(404)

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    writer = B01ObservationWriter(collector_db)
    collector = BinanceUSDMDerivativesCollector(
        writer=writer, adapter=BinanceUSDMDerivativesAdapter(),
        clock=lambda: "2026-12-27T00:00:01Z",
        epoch_factory=lambda: "radar-generated-epoch",
    )
    try:
        result = await collector.collect_market(
            market_id="market-1", symbol="BTC/USDT",
            comparability_key={
                "metric_id": "open_interest", "unit": "OTHER",
                "contract_type": "LINEAR", "settlement_currency": "USDT",
                "contract_multiplier": "1",
            },
            period="5m", notional_currency=None, client=client,
        )
    finally:
        await client.aclose()

    assert result["connection_epoch"] == "radar-generated-epoch"
    assert result["data_state"] == "PARTIAL"
    assert all(item["status"] == "PARTIAL" for item in result["metrics"].values())
    assert result["metrics"]["funding"]["written"] == 1
    assert result["metrics"]["open_interest_current"]["written"] == 1
    assert result["metrics"]["open_interest_history"]["written"] == 1
    assert result["metrics"]["long_short_global_accounts"]["written"] == 1

    funding = collector_db.execute(
        "SELECT rate_kind,funding_interval_seconds,data_state FROM funding_observations"
    ).fetchone()
    assert tuple(funding) == ("SETTLED", None, "PARTIAL")
    oi_rows = collector_db.execute(
        "SELECT raw_unit,provider_notional_decimal,notional_currency,data_state "
        "FROM open_interest_observations ORDER BY raw_value_decimal"
    ).fetchall()
    assert len(oi_rows) == 2
    assert all(row["raw_unit"] == "OTHER" and row["data_state"] == "PARTIAL" for row in oi_rows)
    assert all(row["notional_currency"] is None for row in oi_rows)
    assert [row["provider_notional_decimal"] for row in oi_rows] == [None, "13000000"]
    long_short = collector_db.execute(
        "SELECT population_definition,time_window_seconds,data_state FROM long_short_observations"
    ).fetchone()
    assert tuple(long_short) == ("ALL_TRADER_ACCOUNTS", 300, "PARTIAL")
    states = collector_db.execute(
        "SELECT connection_health,integrity_status FROM orderbook_stream_state"
    ).fetchall()
    assert len(states) == 4
    assert all(tuple(row) == ("CONNECTED", "UNVERIFIED") for row in states)


@pytest.mark.asyncio
async def test_collector_isolates_rate_limit_to_funding_metric(collector_db):
    def handler(request):
        path = request.url.path
        if path.endswith("/fundingInfo"):
            return httpx.Response(429, headers={"Retry-After": "9"}, json={"code": -1003})
        if path.endswith("/openInterest"):
            return httpx.Response(200, json={
                "symbol": "BTCUSDT", "openInterest": "123.4", "time": 1_700_000_000_100,
            })
        if path.endswith("/openInterestHist"):
            return httpx.Response(200, json=[{
                "symbol": "BTCUSDT", "sumOpenInterest": "200.5",
                "sumOpenInterestValue": "13000000", "timestamp": 1_700_000_000_200,
            }])
        if path.endswith("/globalLongShortAccountRatio"):
            return httpx.Response(200, json=[{
                "symbol": "BTCUSDT", "longShortRatio": "1.5",
                "longAccount": "0.6", "shortAccount": "0.4",
                "timestamp": 1_700_000_000_300,
            }])
        return httpx.Response(404)

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    collector = BinanceUSDMDerivativesCollector(
        writer=B01ObservationWriter(collector_db), adapter=BinanceUSDMDerivativesAdapter(),
        clock=lambda: "2026-12-27T00:00:01Z", epoch_factory=lambda: "epoch-isolated",
    )
    try:
        result = await collector.collect_market(
            market_id="market-1", symbol="BTCUSDT",
            comparability_key={"metric_id":"open_interest","unit":"OTHER"},
            client=client,
        )
    finally:
        await client.aclose()

    assert result["metrics"]["funding"] == {
        "status": "UNAVAILABLE", "reason": "http_429_retry_after_9", "written": 0
    }
    assert result["metrics"]["open_interest_current"]["status"] == "PARTIAL"
    states = {
        row["metric_id"]: (row["connection_health"], row["integrity_status"], row["reason_code"])
        for row in collector_db.execute("SELECT * FROM orderbook_stream_state")
    }
    assert states["funding"] == ("RATE_LIMITED", "STALE", "http_429_retry_after_9")
    assert states["open_interest_current"] == ("CONNECTED", "UNVERIFIED", "rest_poll_no_continuity_proof")


@pytest.mark.asyncio
async def test_collector_persists_liquidation_stream_as_partial_unverified_and_stops(tmp_path):
    class FakeAdapter:
        async def liquidation_events(self, stop, *, amount_unit, market_id_by_symbol):
            yield BinanceLiquidationRecord(
                symbol="BTCUSDT", side="LONG", amount=Decimal("0.01"),
                amount_unit=amount_unit, price=Decimal("65000"),
                source_event_ts="2026-12-27T00:00:00Z", event_time_ms=1_700_000_000_000,
                order_side="SELL", provider_event_id=None, dedupe_key="composite-key",
                dedupe_method_version="composite-sha256-v1",
            )
            stop.set()

    path = tmp_path / "radar-b01-liquidation-service-test.db"
    reset_and_apply(str(path))
    conn = open_connection(path)
    _seed_derivatives_market(conn)
    collector = BinanceUSDMDerivativesCollector(
        writer=B01ObservationWriter(conn), adapter=FakeAdapter(),
        clock=lambda: "2026-12-27T00:00:01Z", epoch_factory=lambda: "epoch-liquidation",
    )
    stop = asyncio.Event()
    try:
        count = await collector.collect_liquidations(
            stop=stop, symbol="BTCUSDT", market_id="market-1", amount_unit="BASE_ASSET"
        )
        assert count == 1
        row = conn.execute(
            "SELECT side,amount_unit,integrity_status,data_state FROM liquidation_events"
        ).fetchone()
        assert tuple(row) == ("LONG", "BASE_ASSET", "UNVERIFIED", "PARTIAL")
        state = conn.execute(
            "SELECT connection_health,integrity_status,reason_code FROM orderbook_stream_state "
            "WHERE metric_id='liquidations_sampled'"
        ).fetchone()
        assert tuple(state) == ("DISCONNECTED", "STALE", "stop_requested")
    finally:
        conn.close()


@pytest.mark.asyncio
async def test_collector_isolates_one_metric_persistence_semantic_failure(collector_db):
    class FakeAdapter:
        async def fetch_funding_history(self, symbol, *, limit, client=None):
            return []

        async def fetch_open_interest(self, symbol, *, client=None):
            return SimpleNamespace(
                source_time_ms=1_700_000_000_000,
                source_ts="2023-11-14T22:13:20Z",
                observation=OpenInterestObservation.parse("12", "CONTRACTS"),
            )

        async def fetch_open_interest_history(
            self, symbol, *, period, limit, notional_currency=None, client=None
        ):
            return [
                parse_open_interest_history({
                    "symbol": "BTCUSDT",
                    "sumOpenInterest": "100",
                    "sumOpenInterestValue": "6500000",
                    "timestamp": 1_700_000_000_100,
                })
            ]

        async def fetch_global_long_short(self, symbol, *, period, limit, client=None):
            return [
                parse_global_long_short({
                    "symbol": "BTCUSDT",
                    "longShortRatio": "1.5",
                    "longAccount": "0.6",
                    "shortAccount": "0.4",
                    "timestamp": 1_700_000_000_200,
                }, period=period)
            ]

    collector = BinanceUSDMDerivativesCollector(
        writer=B01ObservationWriter(collector_db),
        adapter=FakeAdapter(),
        clock=lambda: "2026-12-27T00:00:01Z",
        epoch_factory=lambda: "epoch-persistence-isolation",
    )
    result = await collector.collect_market(
        market_id="market-1",
        symbol="BTC/USDT",
        comparability_key={"metric_id": "open_interest", "unit": "OTHER"},
    )

    metrics = result["metrics"]
    assert metrics["open_interest_current"] == {
        "status": "UNAVAILABLE",
        "reason": "adapter_or_persistence_error",
        "written": 0,
    }
    assert metrics["open_interest_history"]["status"] == "PARTIAL"
    assert metrics["open_interest_history"]["written"] == 1
    assert metrics["long_short_global_accounts"]["status"] == "PARTIAL"
    assert metrics["long_short_global_accounts"]["written"] == 1

    assert collector_db.execute(
        "SELECT COUNT(*) FROM open_interest_observations"
    ).fetchone()[0] == 1
    assert collector_db.execute(
        "SELECT COUNT(*) FROM long_short_observations"
    ).fetchone()[0] == 1

    states = {
        row["metric_id"]: (row["connection_health"], row["integrity_status"], row["reason_code"])
        for row in collector_db.execute(
            "SELECT metric_id,connection_health,integrity_status,reason_code FROM orderbook_stream_state"
        )
    }
    assert states["open_interest_current"] == (
        "DEGRADED", "STALE", "adapter_or_persistence_error"
    )
    assert states["open_interest_history"] == (
        "CONNECTED", "UNVERIFIED", "rest_poll_no_continuity_proof"
    )
    assert states["long_short_global_accounts"] == (
        "CONNECTED", "UNVERIFIED", "rest_poll_no_continuity_proof"
    )


@pytest.mark.asyncio
async def test_liquidation_reconnect_replay_is_deduplicated_across_connection_epochs(collector_db):
    event = BinanceLiquidationRecord(
        symbol="BTCUSDT",
        side="LONG",
        amount=Decimal("0.01"),
        amount_unit="BASE_ASSET",
        price=Decimal("65000"),
        source_event_ts="2026-12-27T00:00:00Z",
        event_time_ms=1_700_000_000_000,
        order_side="SELL",
        provider_event_id=None,
        dedupe_key="composite-replay-key-v1",
        dedupe_method_version="composite-sha256-v1",
    )

    class ReplayAdapter:
        def __init__(self, *, stop_after_yield):
            self.stop_after_yield = stop_after_yield

        async def liquidation_events(self, stop, *, amount_unit, market_id_by_symbol):
            yield event
            if self.stop_after_yield:
                stop.set()

    first = BinanceUSDMDerivativesCollector(
        writer=B01ObservationWriter(collector_db),
        adapter=ReplayAdapter(stop_after_yield=True),
        clock=lambda: "2026-12-27T00:00:01Z",
        epoch_factory=lambda: "epoch-before-reconnect",
    )
    first_stop = asyncio.Event()
    assert await first.collect_liquidations(
        stop=first_stop, symbol="BTCUSDT", market_id="market-1",
        amount_unit="BASE_ASSET",
    ) == 1

    second = BinanceUSDMDerivativesCollector(
        writer=B01ObservationWriter(collector_db),
        adapter=ReplayAdapter(stop_after_yield=False),
        clock=lambda: "2026-12-27T00:00:02Z",
        epoch_factory=lambda: "epoch-after-reconnect",
    )
    second_stop = asyncio.Event()
    with pytest.raises(Exception, match="duplicate_observation_identity"):
        await second.collect_liquidations(
            stop=second_stop, symbol="BTCUSDT", market_id="market-1",
            amount_unit="BASE_ASSET",
        )

    rows = collector_db.execute(
        "SELECT connection_epoch,dedupe_key FROM liquidation_events"
    ).fetchall()
    assert len(rows) == 1
    assert tuple(rows[0]) == ("epoch-before-reconnect", "composite-replay-key-v1")
    state = collector_db.execute(
        """SELECT connection_epoch,connection_health,integrity_status,reason_code
           FROM orderbook_stream_state WHERE metric_id='liquidations_sampled'"""
    ).fetchone()
    assert tuple(state) == (
        "epoch-after-reconnect", "DEGRADED", "STALE", "liquidation_stream_error"
    )
