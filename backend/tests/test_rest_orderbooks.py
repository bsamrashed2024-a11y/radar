import json

import pytest

from radar.b01.profiles import REQUIRED_VENUES, validate_profile_registry
from radar.b01.rest_orderbooks import PROFILE_VERSIONS, normalize_rest_snapshot


@pytest.mark.parametrize(
    "exchange_id,symbol,payload,expected_ref",
    [
        ("binance", "BTC/USDT", {
            "lastUpdateId": 101, "bids": [["100", "1"]], "asks": [["101", "2"]],
        }, "101"),
        ("bybit", "BTCUSDT", {
            "s": "BTCUSDT", "u": 102, "ts": 1_700_000_000_000,
            "b": [["100", "1"]], "a": [["101", "2"]],
        }, "102"),
        ("okx", "BTC/USDT", {
            "instId": "BTC-USDT", "seqId": "103", "ts": "1700000000000",
            "bids": [["100", "1", "0", "1"]], "asks": [["101", "2", "0", "1"]],
        }, "103"),
        ("coinbase", "BTC-USD", {
            "product_id": "BTC-USD", "sequence": 104,
            "time": "2026-12-27T00:00:00Z",
            "bids": [["100", "1", "1"]], "asks": [["101", "2", "1"]],
        }, "104"),
        ("kraken", "BTC/USDT", {
            "result": {"XBTUSDT": {
                "last": "105", "bids": [["100", "1", "1700000000"]],
                "asks": [["101", "2", "1700000000"]],
            }},
        }, "105"),
        ("kucoin", "BTC-USDT", {
            "symbol": "BTC-USDT", "sequence": "106", "time": 1_700_000_000_000,
            "bids": [["100", "1"]], "asks": [["101", "2"]],
        }, "106"),
        ("gateio", "BTC/USDT", {
            "id": 107, "current": 1_700_000_000, "update": 108,
            "currency_pair": "BTC_USDT",
            "bids": [["100", "1"]], "asks": [["101", "2"]],
        }, "107"),
        ("bitget", "BTCUSDT", {
            "symbol": "BTCUSDT", "seq": "109", "ts": "1700000000000",
            "bids": [["100", "1"]], "asks": [["101", "2"]],
        }, "109"),
        ("mexc", "BTCUSDT", {
            "lastUpdateId": 110, "bids": [["100", "1"]], "asks": [["101", "2"]],
        }, "110"),
        ("htx", "BTC/USDT", {
            "ts": 1_700_000_000_000, "tick": {
                "version": 111, "bids": [[100, 1, 1]], "asks": [[101, 2, 1]],
            },
        }, "111"),
    ],
)
def test_ten_exchange_rest_profiles_normalize_to_unverified_partial_books(
    exchange_id, symbol, payload, expected_ref
):
    snapshot = normalize_rest_snapshot(
        exchange_id, payload, expected_symbol=symbol, depth_limit=20
    )
    assert snapshot.exchange_id == exchange_id
    assert snapshot.profile_version == PROFILE_VERSIONS[exchange_id]
    assert snapshot.provider_snapshot_ref == expected_ref
    assert snapshot.book.best_bid == 100
    assert snapshot.book.best_ask == 101
    assert snapshot.integrity_status == "UNVERIFIED"
    assert snapshot.checksum_status == "UNSUPPORTED"
    assert snapshot.data_state == "PARTIAL"


def test_rest_profile_manifest_covers_all_ten_venues_without_supported_claims():
    import pathlib

    manifest_path = pathlib.Path(__file__).resolve().parents[1] / "radar" / "b01" / "profiles" / "registry.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    validated = validate_profile_registry(manifest)
    assert set(validated) == REQUIRED_VENUES
    assert set(PROFILE_VERSIONS) == REQUIRED_VENUES
    assert all(v["rest_snapshot"] == "PARSER_FIXTURE_TESTED" for v in validated.values())
    assert all(v["orderbook"] == "PROFILE_REQUIRED" for v in validated.values())


def test_rest_normalizer_rejects_float_levels_and_symbol_mismatch():
    with pytest.raises(ValueError, match="binary_float_not_accepted"):
        normalize_rest_snapshot(
            "binance",
            {"lastUpdateId": 1, "bids": [[100.1, "1"]], "asks": [["101", "1"]]},
            expected_symbol="BTC/USDT", depth_limit=10,
        )
    with pytest.raises(ValueError, match="rest_orderbook_symbol_mismatch"):
        normalize_rest_snapshot(
            "bybit",
            {"s": "ETHUSDT", "b": [["100", "1"]], "a": [["101", "1"]]},
            expected_symbol="BTCUSDT", depth_limit=10,
        )
