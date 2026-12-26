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
                            lambda book, checksum: checksum == "ok")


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


def test_book_fails_closed_without_profile_or_checksum():
    session = BookSession("m", "binance", "epoch-1")
    with pytest.raises(BookValidationError, match="PROFILE_REQUIRED"):
        session.accept_snapshot("1", [("100", "1")], [("101", "1")], checksum="ok")
    session = BookSession("m", "binance", "epoch-1", profile())
    with pytest.raises(BookValidationError, match="checksum_unavailable"):
        session.accept_snapshot("1", [("100", "1")], [("101", "1")])


def test_book_epoch_gap_and_no_cross_epoch_sequence_comparison():
    session = BookSession("m", "binance", "epoch-1", profile())
    session.accept_snapshot("100", [("100", "1")], [("101", "1")], checksum="ok")
    assert session.integrity is BookIntegrity.SYNCED
    session.reconnect("epoch-2")
    assert session.integrity is BookIntegrity.SYNCING and session.last_sequence is None
    with pytest.raises(BookValidationError, match="initial_snapshot_required"):
        session.apply_diff("101", [], [])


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
    assert FundingObservation.parse("0.0001", 28800, "per_interval").annualized_simple_rate() == Decimal("0.1095")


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
    assert leverage_result(venue_reported="3", as_of="t")['status'] == "VENUE_REPORTED"


def test_exchange_profile_requires_explicit_protocol_details():
    p = ExchangeProfile("binance", "spot", "v1", None, None, None, None, None)
    with pytest.raises(ValueError, match="PROFILE_REQUIRED"):
        p.validate_for_orderbook()
