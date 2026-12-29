from decimal import Decimal

import pytest

from radar.b01.liquidity import normalize_book
from radar.b01.metrics import (
    METRIC_REGISTRY,
    compute_depth_at_band,
    compute_depth_metrics,
    compute_slippage,
    compute_spread_metrics,
)


@pytest.fixture
def book():
    return normalize_book(
        [("100", "2"), ("99", "3")],
        [("101", "1"), ("102", "2")],
    )


def test_spread_metrics_use_exact_decimal_formula_and_registry(book):
    result = compute_spread_metrics(book)
    assert result == {
        "spread_absolute": Decimal("1"),
        "mid_price": Decimal("100.5"),
        "spread_bps": Decimal("1") / Decimal("100.5") * Decimal("10000"),
    }
    definition = METRIC_REGISTRY["spread_bps"]
    assert definition.unit == "basis_points"
    assert definition.formula_id == "spread_over_mid_times_10000"
    assert definition.formula_version == "1"


def test_depth_metrics_respect_explicit_depth_limit(book):
    full = compute_depth_metrics(book)
    top = compute_depth_metrics(book, depth_limit=1)
    assert full["bid_depth_quote"] == Decimal("497")
    assert full["ask_depth_quote"] == Decimal("305")
    assert full["depth_imbalance"] == Decimal("192") / Decimal("802")
    assert top["bid_depth_quote"] == Decimal("200")
    assert top["ask_depth_quote"] == Decimal("101")
    assert top["depth_limit"] == 1


@pytest.mark.parametrize("invalid", [0, -1, True, 1.5, "2"])
def test_depth_limit_rejects_invalid_values(book, invalid):
    with pytest.raises(ValueError, match="depth_limit_must_be_positive"):
        compute_depth_metrics(book, depth_limit=invalid)


def test_depth_band_requires_explicit_positive_owner_selected_band(book):
    result = compute_depth_at_band(book, "100")
    assert result["band_bps"] == Decimal("100")
    assert result["bid_depth_quote"] == Decimal("200")  # 99 is outside the band
    assert result["ask_depth_quote"] == Decimal("101")  # 102 is outside the band
    assert result["formula_id"] == "sum_price_times_quantity_within_mid_price_band"
    with pytest.raises(ValueError):
        compute_depth_at_band(book, "0")


def test_slippage_uses_vwap_and_returns_unavailable_when_depth_is_insufficient(book):
    buy = compute_slippage(book, "150", side="BUY")
    expected_vwap = Decimal("150") / (Decimal("1") + Decimal("49") / Decimal("102"))
    expected_bps = (expected_vwap / Decimal("101") - Decimal("1")) * Decimal("10000")
    assert buy["status"] == "OK"
    assert buy["value"] == expected_bps
    assert compute_slippage(book, "150", side="SELL")["value"] == Decimal("0")
    insufficient = compute_slippage(book, "1000", side="BUY")
    assert insufficient["value"] is None
    assert insufficient["status"] == "insufficient_depth"


def test_slippage_rejects_unknown_side(book):
    with pytest.raises(ValueError, match="side_must_be_BUY_or_SELL"):
        compute_slippage(book, "100", side="HOLD")
