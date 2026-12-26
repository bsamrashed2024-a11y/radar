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
    with pytest.raises(ValueError, match="notional_currency_required"):
        OpenInterestObservation.parse("10", "USD", "10")


def test_comparability_blocks_mismatched_populations_and_units():
    a = {"contract_type":"linear", "settlement_currency":"USDT", "contract_multiplier":"1",
         "funding_interval_seconds":28800, "population_definition":"accounts", "unit":"USD", "time_window_seconds":3600}
    b = dict(a, population_definition="positions")
    assert not comparable(a, b)
    with pytest.raises(ValueError, match="NOT_COMPARABLE"):
        aggregate_values([(Decimal("1"), a), (Decimal("2"), b)])


def test_leverage_never_invents_missing_inputs():
    assert leverage_result(computed="5", inputs_fresh=False, formula_id="f1", as_of="t")['status'] == "UNAVAILABLE"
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
    assert reset_and_apply(str(db_path)) == [1, 2, 3, 4, 5, 6, 7]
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
            "liquidation_events", "capability_evidence"} <= names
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
    assert all(v["orderbook"] == "PROFILE_REQUIRED" for v in validated.values())
    assert all(v["derivatives"] == "ADAPTER_REQUIRED" for v in validated.values())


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
    assert leverage_result(computed="5", inputs_fresh=True, formula_id="f1",
                           formula_version="1", as_of="t", source_id="binance")["status"] == "COMPUTED"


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
