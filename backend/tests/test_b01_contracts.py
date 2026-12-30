from decimal import Decimal
import pytest

from radar.b01.decimal_utils import canonical_decimal, decimal_value, DecimalValueError
from radar.b01.liquidity import (BookIntegrity, BookSession, BookValidationError,
                                 VenueBookProfile, normalize_book, slippage_bps)
from radar.b01.derivatives import (FundingObservation, OpenInterestObservation,
                                   aggregate_values, comparable, leverage_result)
from radar.b01.profiles import ExchangeProfile


def profile():
    return VenueBookProfile("test-v1", lambda old, new: int(new) == int(old) + 1,
                            lambda snap, diff: int(diff) >= int(snap),
                            lambda book, checksum: checksum == "ok",
                            lambda book, bids, asks: (bids, asks))


def test_decimal_exact_and_canonical():
    assert canonical_decimal("001.2300") == "1.23"
    assert decimal_value("0.1") + decimal_value("0.2") == Decimal("0.3")


@pytest.mark.parametrize("value", [float("nan"), float("inf"), 0.1, True, "NaN", "Infinity"])
def test_decimal_rejects_float_and_non_finite(value):
    with pytest.raises(DecimalValueError):
        decimal_value(value)


def test_book_validates_order_duplicates_and_crossed():
    book = normalize_book([("101", "2"), ("100", "3")], [("102", "2"), ("103", "1")])
    assert book.best_bid == Decimal("101")
    with pytest.raises(BookValidationError, match="duplicate_price_level"):
        normalize_book([("101", "1"), ("101", "2")], [("102", "1")])
    with pytest.raises(BookValidationError, match="crossed_or_locked_book"):
        normalize_book([("102", "1")], [("102", "1")])


def test_book_fails_closed_without_profile_and_labels_unsupported_checksum():
    session = BookSession("m", "binance", "epoch-1")
    with pytest.raises(BookValidationError, match="PROFILE_REQUIRED"):
        session.accept_snapshot("1", [("100", "1")], [("101", "1")], checksum="ok")
    unsupported = VenueBookProfile("no-checksum-v1", lambda old, new: int(new) == int(old) + 1,
        lambda snap, diff: int(diff) >= int(snap), lambda book, checksum: None)
    session = BookSession("m", "binance", "epoch-1", unsupported)
    session.accept_snapshot("1", [("100", "1")], [("101", "1")])
    assert session.integrity is BookIntegrity.SYNCED
    assert session.checksum_status == "UNSUPPORTED"


def test_book_epoch_gap_and_no_cross_epoch_sequence_comparison():
    session = BookSession("m", "binance", "epoch-1", profile())
    session.accept_snapshot("100", [("100", "1")], [("101", "1")], checksum="ok")
    assert session.integrity is BookIntegrity.SYNCED
    session.reconnect("epoch-2")
    assert session.integrity is BookIntegrity.SYNCING and session.last_sequence is None
    with pytest.raises(BookValidationError, match="initial_snapshot_required"):
        session.apply_diff("101", [], [])
    session.accept_snapshot("1", [("100", "1")], [("101", "1")], checksum="ok")
    session.apply_diff("2", [("100.5", "2")], [("101.5", "2")], checksum="ok")
    assert session.last_sequence == "2" and session.integrity is BookIntegrity.SYNCED


def test_gap_invalidates_book():
    session = BookSession("m", "binance", "epoch-1", profile())
    session.accept_snapshot("100", [("100", "1")], [("101", "1")], checksum="ok")
    with pytest.raises(BookValidationError, match="sequence_gap"):
        session.apply_diff("103", [], [])
    assert session.integrity is BookIntegrity.GAP_DETECTED and session.book is None


def test_slippage_returns_none_for_insufficient_depth():
    levels = normalize_book([("100", "1")], [("101", "1")]).asks
    assert slippage_bps(levels, "200", side="BUY") is None


def test_funding_interval_required_for_annualization():
    obs = FundingObservation.parse("0.0001")
    with pytest.raises(ValueError, match="funding_annualization_semantics_required"):
        obs.annualized_simple_rate()
    assert FundingObservation.parse("0.0001", 28800, "SIMPLE_PER_INTERVAL").annualized_simple_rate() == Decimal("0.1095")


def test_open_interest_preserves_unit_and_notional_currency():
    oi = OpenInterestObservation.parse("123.4500", "CONTRACTS", "9876.5", "USD")
    assert oi.raw_value == Decimal("123.4500") and oi.raw_unit == "CONTRACTS"
    untyped = OpenInterestObservation.parse("10", "OTHER", "10")
    assert untyped.provider_notional == Decimal("10")
    assert untyped.notional_currency is None
    with pytest.raises(ValueError, match="open_interest_notional_value_required_for_currency"):
        OpenInterestObservation.parse("10", "OTHER", None, "USDT")


def test_comparability_blocks_mismatched_populations_and_units():
    a = {"contract_type":"linear", "settlement_currency":"USDT", "contract_multiplier":"1",
         "funding_interval_seconds":28800, "population_definition":"accounts", "unit":"USD", "time_window_seconds":3600}
    b = dict(a, population_definition="positions")
    assert not comparable(a, b)
    with pytest.raises(ValueError, match="NOT_COMPARABLE"):
        aggregate_values([(Decimal("1"), a), (Decimal("2"), b)])


def test_leverage_never_invents_missing_inputs():
    assert leverage_result(computed="5", formula_id="f1", as_of="t")['status'] == "UNAVAILABLE"
    assert leverage_result(venue_reported="3", as_of="t", source_id="binance")['status'] == "VENUE_REPORTED"


def test_exchange_profile_requires_explicit_protocol_details():
    p = ExchangeProfile("binance", "spot", "v1", None, None, None, None, None)
    with pytest.raises(ValueError, match="PROFILE_REQUIRED"):
        p.validate_for_orderbook()


def test_slippage_computes_price_impact_for_filled_depth():
    levels = normalize_book([("100", "2")], [("101", "1"), ("102", "2")]).asks
    impact = slippage_bps(levels, "150", side="BUY")
    assert impact is not None and impact > 0


def test_b01_migration_is_additive_and_preserves_legacy_primary_keys(tmp_path):
    from radar.db.migrations import reset_and_apply
    from radar.db.connection import open_connection
    db_path = tmp_path / "b01.db"
    assert reset_and_apply(str(db_path)) == [1, 2, 3, 4, 5, 6, 7, 8, 9]
    conn = open_connection(db_path)
    expected_pk = {
        "orderbook_snapshots": ["market_id", "ts_utc"],
        "funding_rates": ["market_id", "ts_utc"],
        "open_interest": ["market_id", "ts_utc"],
        "long_short": ["market_id", "ts_utc"],
    }
    for table, expected in expected_pk.items():
        rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
        actual = [row["name"] for row in sorted((r for r in rows if r["pk"]), key=lambda r: r["pk"])]
        assert actual == expected
    names = {r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"orderbook_observations", "orderbook_observation_levels", "orderbook_stream_state",
            "funding_observations", "open_interest_observations", "long_short_observations",
            "liquidation_events", "capability_evidence", "leverage_observations"} <= names
    conn.close()


def test_liquidation_identity_prefers_provider_id_and_hashes_fallback():
    from radar.b01.derivatives import liquidation_identity
    provider, method = liquidation_identity(source_id="binance", market_id="m", provider_event_id="evt-1",
        event_timestamp="t", side="LONG", amount="2", amount_unit="CONTRACTS")
    assert provider == "provider:m:evt-1" and method == "provider-id-v1"
    a = liquidation_identity(source_id="binance", market_id="m", provider_event_id=None,
        event_timestamp="t", side="LONG", amount="2.00", amount_unit="CONTRACTS")
    b = liquidation_identity(source_id="binance", market_id="m", provider_event_id=None,
        event_timestamp="t", side="LONG", amount="2", amount_unit="CONTRACTS")
    assert a == b and a[0].startswith("heuristic:")


def test_liquidity_metric_registry_and_metrics_are_exact():
    from radar.b01.metrics import METRIC_REGISTRY, compute_spread_metrics, compute_depth_metrics, compute_slippage
    book = normalize_book([("100", "2")], [("102", "2")])
    assert compute_spread_metrics(book)["spread_bps"] == Decimal(10000) * Decimal(2) / Decimal(101)
    assert compute_depth_metrics(book)["unit"] == "QUOTE_CURRENCY"
    assert compute_slippage(book, "1000", side="BUY")["status"] == "insufficient_depth"
    assert METRIC_REGISTRY["spread_bps"].formula_version == "1"


def test_resync_reconciles_only_contiguous_profiled_diff_chain():
    from radar.b01.liquidity import reconcile_snapshot_and_diffs
    book, last = reconcile_snapshot_and_diffs(
        profile(), "100", [("100", "1")], [("101", "1")],
        [("101", [("100.5", "1")], [("101.5", "1")], "ok"),
         ("102", [("100.6", "1")], [("101.6", "1")], "ok")],
        checksum="ok",
    )
    assert last == "102" and book.best_bid == Decimal("100.6")
    with pytest.raises(BookValidationError, match="sequence_gap"):
        reconcile_snapshot_and_diffs(
            profile(), "100", [("100", "1")], [("101", "1")],
            [("101", [("100.5", "1")], [("101.5", "1")], "ok"),
             ("103", [("100.6", "1")], [("101.6", "1")], "ok")],
            checksum="ok",
        )


def test_ten_venue_profile_registry_is_complete_and_fail_closed():
    import json
    from pathlib import Path
    from radar.b01.profiles import validate_profile_registry, REQUIRED_VENUES
    registry_path = Path(__file__).resolve().parents[1] / "radar" / "b01" / "profiles" / "registry.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    validated = validate_profile_registry(registry)
    assert set(validated) == REQUIRED_VENUES
    assert validated["binance"]["orderbook"] == "FIXTURE_VERIFIED"
    assert validated["bybit"]["orderbook"] == "FIXTURE_VERIFIED"
    assert validated["okx"]["orderbook"] == "FIXTURE_VERIFIED"
    assert all(v["orderbook"] == "PROFILE_REQUIRED" for k, v in validated.items()
               if k not in {"binance", "bybit", "okx"})
    assert validated["binance"]["derivatives"] == "READY_FOR_TEST"
    assert all(v["derivatives"] == "ADAPTER_REQUIRED" for venue, v in validated.items()
               if venue != "binance")


def test_binance_spot_depth_snapshot_diff_and_checksum_state():
    from radar.b01.binance_spot_depth import build_session, accept_snapshot, parse_depth_event, apply_event
    snapshot = {"lastUpdateId": 100, "bids": [["100", "2"], ["99", "3"]],
                "asks": [["102", "2"], ["103", "3"]]}
    session = build_session(market_id="m", source_id="binance", connection_epoch="epoch-1")
    accept_snapshot(session, snapshot)
    assert session.integrity is BookIntegrity.SYNCED
    assert session.checksum_status == "UNSUPPORTED"
    event = parse_depth_event({"e":"depthUpdate", "E":123, "s":"BTCUSDT", "U":101, "u":102,
        "b":[["100", "0"], ["99.5", "1"]], "a":[["102", "1"]]}, expected_symbol="BTCUSDT")
    assert apply_event(session, event) == "APPLIED"
    assert session.book.best_bid == Decimal("99.5")
    assert session.last_sequence == "101:102"
    assert apply_event(session, parse_depth_event({"e":"depthUpdate", "s":"BTCUSDT", "U":100, "u":102,
        "b":[], "a":[]})) == "STALE_IGNORED"


def test_binance_spot_depth_gap_invalidates_local_book():
    from radar.b01.binance_spot_depth import build_session, accept_snapshot, parse_depth_event, apply_event
    session = build_session(market_id="m", source_id="binance", connection_epoch="epoch-1")
    accept_snapshot(session, {"lastUpdateId": 100, "bids":[["100","1"]], "asks":[["101","1"]]})
    apply_event(session, parse_depth_event({"e":"depthUpdate", "s":"BTCUSDT", "U":101, "u":102,
        "b":[], "a":[]}))
    with pytest.raises(BookValidationError, match="sequence_gap"):
        apply_event(session, parse_depth_event({"e":"depthUpdate", "s":"BTCUSDT", "U":104, "u":104,
            "b":[], "a":[]}))
    assert session.integrity is BookIntegrity.GAP_DETECTED and session.book is None


def test_binance_spot_snapshot_resync_reconciles_buffered_events():
    from radar.b01.binance_spot_depth import reconcile_buffered_events
    book, sequence = reconcile_buffered_events(
        {"lastUpdateId":100, "bids":[["100","2"],["99","3"]], "asks":[["102","2"]]},
        [
            {"e":"depthUpdate", "s":"BTCUSDT", "U":101, "u":102,
             "b":[["100","0"],["99.5","1"]], "a":[]},
            {"e":"depthUpdate", "s":"BTCUSDT", "U":103, "u":104,
             "b":[], "a":[["101.5","2"]]},
        ], expected_symbol="BTCUSDT",
    )
    assert sequence == "103:104"
    assert book.best_bid == Decimal("99.5") and book.best_ask == Decimal("101.5")


def test_binance_spot_protocol_rejects_bad_payloads_and_classifies_http():
    from radar.b01.binance_spot_depth import (parse_depth_event, validate_snapshot_limit,
        classify_http_error, BinanceDepthProtocolError)
    with pytest.raises(BinanceDepthProtocolError, match="symbol_mismatch"):
        parse_depth_event({"e":"depthUpdate", "s":"ETHUSDT", "U":1, "u":1, "b":[], "a":[]},
                          expected_symbol="BTCUSDT")
    with pytest.raises(BinanceDepthProtocolError, match="decimal_strings_required"):
        parse_depth_event({"e":"depthUpdate", "s":"BTCUSDT", "U":1, "u":1,
                           "b":[[100, 1]], "a":[]})
    assert validate_snapshot_limit(7500) == 7500
    with pytest.raises(ValueError):
        validate_snapshot_limit(7501)
    assert classify_http_error(429) == "RATE_LIMITED"
    assert classify_http_error(403) == "ACCESS_DENIED"
    assert classify_http_error(451) == "GEO_BLOCKED"


def test_binance_fixture_verified_is_not_live_supported():
    import json
    from pathlib import Path
    from radar.b01.profiles import validate_profile_registry
    path = Path(__file__).resolve().parents[1] / "radar" / "b01" / "profiles" / "registry.json"
    registry = validate_profile_registry(json.loads(path.read_text(encoding="utf-8")))
    assert registry["binance"]["orderbook"] == "FIXTURE_VERIFIED"
    assert registry["binance"]["derivatives"] == "READY_FOR_TEST"


@pytest.mark.asyncio
async def test_binance_snapshot_transport_uses_explicit_limit_and_parses_response():
    import httpx
    from radar.b01.binance_spot_depth import BinanceSpotDepthAdapter
    requests = []
    async def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"lastUpdateId": 5,
            "bids":[["100", "1"]], "asks":[["101", "1"]]})
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    try:
        payload = await BinanceSpotDepthAdapter().fetch_snapshot("BTC/USDT", limit=100, client=client)
    finally:
        await client.aclose()
    assert payload["lastUpdateId"] == 5
    assert requests[0].url.path == "/api/v3/depth"
    assert requests[0].url.params["limit"] == "100"


@pytest.mark.asyncio
async def test_binance_snapshot_transport_preserves_rate_limit_state():
    import httpx
    from radar.b01.binance_spot_depth import BinanceSpotDepthAdapter, BinanceHttpStateError
    async def handler(request):
        return httpx.Response(429, headers={"Retry-After":"3"}, json={"code":-1003})
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    try:
        with pytest.raises(BinanceHttpStateError) as error:
            await BinanceSpotDepthAdapter().fetch_snapshot("BTCUSDT", limit=100, client=client)
    finally:
        await client.aclose()
    assert error.value.state == "RATE_LIMITED" and error.value.retry_after == "3"


def test_binance_depth_stream_url_is_explicit_and_symbol_normalized():
    from radar.b01.binance_spot_depth import BinanceSpotDepthAdapter
    adapter = BinanceSpotDepthAdapter()
    assert adapter.depth_stream_url("BTC/USDT") == "wss://stream.binance.com:9443/ws/btcusdt@depth@100ms"
    with pytest.raises(ValueError, match="unsupported_depth_update_speed"):
        adapter.depth_stream_url("BTCUSDT", update_speed="250ms")


def test_binance_buffer_resync_rejects_sequence_gap_and_symbol_mix():
    from radar.b01.binance_spot_depth import reconcile_buffered_events, BinanceDepthProtocolError
    snapshot = {"lastUpdateId":100, "bids":[["100","1"]], "asks":[["101","1"]]}
    gap_events = [
        {"e":"depthUpdate", "s":"BTCUSDT", "U":101, "u":102, "b":[], "a":[]},
        {"e":"depthUpdate", "s":"BTCUSDT", "U":104, "u":105, "b":[], "a":[]},
    ]
    with pytest.raises(BookValidationError, match="sequence_gap"):
        reconcile_buffered_events(snapshot, gap_events, expected_symbol="BTCUSDT")
    with pytest.raises(BinanceDepthProtocolError, match="symbol_mismatch"):
        reconcile_buffered_events(snapshot, [dict(gap_events[0], s="ETHUSDT")], expected_symbol="BTCUSDT")


def test_binance_invalid_replacement_snapshot_invalidates_prior_book():
    from radar.b01.binance_spot_depth import build_session, accept_snapshot
    session = build_session(market_id="m", source_id="binance", connection_epoch="e")
    accept_snapshot(session, {"lastUpdateId": 1, "bids":[["100","1"]], "asks":[["101","1"]]})
    with pytest.raises(Exception):
        accept_snapshot(session, {"lastUpdateId": 2, "bids":[["102","1"]], "asks":[["101","1"]]})
    assert session.book is None and session.last_sequence is None
    assert session.integrity is BookIntegrity.GAP_DETECTED


def test_binance_depth_adapter_rejects_non_binance_profile():
    from radar.b01.binance_spot_depth import accept_snapshot
    session = BookSession("m", "binance", "e", profile())
    with pytest.raises(BookValidationError, match="binance_spot_profile_required"):
        accept_snapshot(session, {"lastUpdateId":1, "bids":[["100","1"]], "asks":[["101","1"]]})
    assert session.book is None


def test_binance_http_418_is_rate_limited_not_geo_blocked():
    from radar.b01.binance_spot_depth import classify_http_error
    assert classify_http_error(418) == "RATE_LIMITED"


@pytest.mark.parametrize("interval", [True, 0, -1, 1.5, "28800"])
def test_funding_interval_requires_positive_integer(interval):
    with pytest.raises(ValueError, match="invalid_funding_interval"):
        FundingObservation.parse("0.0001", interval, "SIMPLE_PER_INTERVAL")


def test_funding_annualization_rejects_unknown_convention():
    obs = FundingObservation.parse("0.0001", 28800, "UNKNOWN")
    with pytest.raises(ValueError, match="funding_annualization_semantics_required"):
        obs.annualized_simple_rate()


def test_leverage_requires_source_and_versioned_formula_provenance():
    assert leverage_result(venue_reported="3", as_of="t")["status"] == "UNAVAILABLE"
    result = leverage_result(
        computed="5", formula_id="f1", formula_version="1",
        as_of="2026-12-27T00:00:01Z", source_id="binance",
        input_source_ids=["binance"], freshness_policy_id="test-policy-v1",
        source_timestamps={"binance": "2026-12-27T00:00:00Z"},
        freshness_max_age_seconds={"binance": 60},
    )
    assert result["status"] == "COMPUTED"
    assert result["freshness_evidence"][0]["age_seconds"] == 1.0
    stale = leverage_result(
        computed="5", formula_id="f1", formula_version="1",
        as_of="2026-12-27T00:00:01Z", source_id="binance",
        input_source_ids=["binance"], freshness_policy_id="test-policy-v1",
        source_timestamps={"binance": "2026-12-26T23:59:00Z"},
        freshness_max_age_seconds={"binance": 30},
    )
    assert stale["status"] == "UNAVAILABLE"
    assert stale["reason_code"] == "stale_source"


def test_rejected_replacement_snapshot_never_leaves_old_book_readable():
    session = BookSession("m", "binance", "epoch-1", profile())
    session.accept_snapshot("10", [("100","1")], [("101","1")], checksum="ok")
    with pytest.raises(BookValidationError, match="snapshot_rejected"):
        session.accept_snapshot("11", [("102","1")], [("101","1")], checksum="ok")
    assert session.book is None
    assert session.last_sequence is None
    assert session.integrity is BookIntegrity.GAP_DETECTED


def test_snapshot_requires_nonempty_sequence_and_checksum_verdict_type():
    session = BookSession("m", "binance", "epoch-1", profile())
    with pytest.raises(BookValidationError, match="snapshot_sequence_required"):
        session.accept_snapshot("", [("100","1")], [("101","1")], checksum="ok")
    invalid = VenueBookProfile("bad-verdict-v1", lambda a,b: True, lambda a,b: True,
                               lambda book, checksum: 1)
    session = BookSession("m", "binance", "epoch-1", invalid)
    with pytest.raises(BookValidationError, match="invalid_checksum_verdict"):
        session.accept_snapshot("1", [("100","1")], [("101","1")])
    assert session.integrity is BookIntegrity.UNVERIFIED and session.book is None


def test_invalid_checksum_verdict_on_diff_invalidates_previous_book():
    calls = {"count": 0}
    def checksum(_book, _checksum):
        calls["count"] += 1
        return True if calls["count"] == 1 else 1
    p = VenueBookProfile("strict-checksum-v1", lambda old,new: int(new) == int(old) + 1,
                         lambda snap,diff: int(diff) >= int(snap), checksum,
                         lambda book,bids,asks: (bids,asks))
    session = BookSession("m", "binance", "e", p)
    session.accept_snapshot("1", [("100","1")], [("101","1")])
    with pytest.raises(BookValidationError, match="invalid_checksum_verdict"):
        session.apply_diff("2", [("100.5","1")], [("101","1")])
    assert session.book is None
    assert session.integrity is BookIntegrity.UNVERIFIED


def test_resync_rejects_non_boolean_checksum_verdict():
    from radar.b01.liquidity import reconcile_snapshot_and_diffs
    p = VenueBookProfile("strict-checksum-v1", lambda old,new: True,
                         lambda snap,diff: True, lambda book,checksum: 1,
                         lambda book,bids,asks: (bids,asks))
    with pytest.raises(BookValidationError, match="invalid_checksum_verdict"):
        reconcile_snapshot_and_diffs(
            p, "1", [("100","1")], [("101","1")], [], checksum=None
        )


@pytest.mark.asyncio
async def test_binance_spot_depth_stream_stop_signal_interrupts_blocked_receive():
    import asyncio
    from radar.b01.binance_spot_depth import BinanceSpotDepthAdapter
    class FakeWebSocket:
        async def recv(self):
            await asyncio.sleep(30)
    class FakeConnection:
        async def __aenter__(self):
            return FakeWebSocket()
        async def __aexit__(self, exc_type, exc, tb):
            return False
    def fake_connect(*args, **kwargs):
        return FakeConnection()
    stop = asyncio.Event()
    stream = BinanceSpotDepthAdapter().events("BTC/USDT:USDT", stop, connect=fake_connect)
    pending = asyncio.create_task(stream.__anext__())
    await asyncio.sleep(0)
    stop.set()
    with pytest.raises(StopAsyncIteration):
        await asyncio.wait_for(pending, timeout=1)


def test_binance_spot_symbol_normalization_supports_ccxt_settlement_suffix():
    from radar.b01.binance_spot_depth import BinanceSpotDepthAdapter
    adapter = BinanceSpotDepthAdapter()
    assert adapter.depth_stream_url("BTC/USDT:USDT") == "wss://stream.binance.com:9443/ws/btcusdt@depth@100ms"


def test_migration_008_preserves_legacy_funding_kind_as_unclassified(tmp_path):
    from radar.db.migrations import reset_and_apply
    from radar.db.connection import open_connection
    path = tmp_path / "migration-008.db"
    assert reset_and_apply(str(path)) == [1, 2, 3, 4, 5, 6, 7, 8, 9]
    conn = open_connection(path)
    columns = {row["name"]: row for row in conn.execute("PRAGMA table_info(funding_observations)")}
    assert columns["rate_kind"]["dflt_value"] == "'UNCLASSIFIED'"
    assert "leverage_observations" in {
        row["name"] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
    }
    conn.close()


def test_depth_at_explicit_mid_price_band_uses_quote_notional_and_no_default():
    from radar.b01.metrics import METRIC_REGISTRY, compute_depth_at_band
    book = normalize_book(
        [("100", "2"), ("99", "3")],
        [("102", "2"), ("103", "3")],
    )
    result = compute_depth_at_band(book, "100")
    assert result["mid_price"] == Decimal("101")
    assert result["lower_price"] == Decimal("99.99")
    assert result["upper_price"] == Decimal("102.01")
    assert result["bid_depth_quote"] == Decimal("200")
    assert result["ask_depth_quote"] == Decimal("204")
    assert result["bid_levels_included"] == 1
    assert result["ask_levels_included"] == 1
    assert result["unit"] == "QUOTE_CURRENCY"
    assert result["formula_version"] == "1"
    assert METRIC_REGISTRY["depth_band_quote"].comparability_key == "market_id|side|band_bps"


@pytest.mark.parametrize("band", [0, -1, True, "NaN", "Infinity"])
def test_depth_at_band_rejects_invalid_owner_supplied_band(band):
    from radar.b01.metrics import compute_depth_at_band
    book = normalize_book([("100", "1")], [("101", "1")])
    with pytest.raises((ValueError, DecimalValueError)):
        compute_depth_at_band(book, band)
