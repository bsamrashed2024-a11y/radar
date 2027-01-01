from datetime import datetime, timedelta, timezone
from dataclasses import replace

import pytest

from radar.meme.listings import ListingContractError, ListingObservation, listings_as_of

AS_OF = datetime(2026, 1, 1, 0, 20, tzinfo=timezone.utc)


def listing(observation_id="listing-1", status="ACTIVE", exchange="binance", market="ABC-USDT",
            first_seen=AS_OF-timedelta(seconds=10), payload="a"*64, base_asset="eip155:1/erc20:0xabc"):
    source_ts = first_seen-timedelta(seconds=2)
    return ListingObservation(
        observation_id, exchange, market, base_asset, "cex:usdt", "ABC", "USDT", status,
        f"source:{exchange}", f"fixture:{market}:{status}", source_ts, first_seen,
        first_seen+timedelta(seconds=1), first_seen+timedelta(seconds=2),
        first_seen+timedelta(seconds=3), None, "TEST_FIXTURE", "TEST_FIXTURE",
        "ADAPTER_REQUIRED", "PARTIAL", payload, ("fixture_only",),
    )


def test_as_of_keeps_distinct_asset_identities_and_preserves_provenance():
    a = listing()
    same_symbol_other_chain = listing(
        observation_id="listing-2", exchange="bybit", market="ABC-USDT",
        base_asset="solana:mainnet/token:abc",
    )
    result = listings_as_of([a, same_symbol_other_chain], as_of=AS_OF)
    assert len(result.observations) == 2
    assert result.observations[0].base_asset_id != result.observations[1].base_asset_id
    assert all(item.data_state == "TEST_FIXTURE" for item in result.observations)
    assert result.conflicted_listing_keys == ()


def test_future_or_not_yet_ingested_listing_is_not_visible_as_of():
    future = listing(first_seen=AS_OF+timedelta(seconds=5))
    result = listings_as_of([future], as_of=AS_OF)
    assert result.observations == ()


def test_conflicting_lifecycle_states_are_reported_not_silently_collapsed():
    active = listing(observation_id="active", status="ACTIVE")
    suspended = listing(
        observation_id="suspended", status="SUSPENDED",
        first_seen=AS_OF-timedelta(seconds=10), payload="b"*64,
    )
    result = listings_as_of([active, suspended], as_of=AS_OF)
    assert len(result.observations) == 2
    assert result.conflicted_listing_keys == (("binance", "ABC-USDT", "eip155:1/erc20:0xabc", "cex:usdt"),)


def test_exact_replay_is_deduplicated_but_payload_conflict_fails_closed():
    original = listing()
    replay = listings_as_of([original, original], as_of=AS_OF)
    assert len(replay.observations) == 1
    assert replay.duplicate_observation_ids == ("listing-1",)
    conflicting = listing(payload="b"*64)
    with pytest.raises(ListingContractError, match="payload_conflict"):
        listings_as_of([original, conflicting], as_of=AS_OF)


def test_invalid_symbol_or_non_monotonic_timestamps_are_rejected():
    bad_symbol = ListingObservation(
        "bad", "binance", "abc-usdt", "asset:abc", "asset:usdt", "abc", "USDT",
        "ACTIVE", "source", "ref", AS_OF, AS_OF, AS_OF, AS_OF, AS_OF, None,
        "TEST_FIXTURE", "TEST_FIXTURE", "ADAPTER_REQUIRED", "PARTIAL", "c"*64, (),
    )
    with pytest.raises(ListingContractError, match="uppercase"):
        listings_as_of([bad_symbol], as_of=AS_OF)
    bad_time = listing(first_seen=AS_OF-timedelta(seconds=1))
    bad_time = replace(bad_time, received_at=AS_OF-timedelta(seconds=5))
    with pytest.raises(ListingContractError, match="monotonic"):
        listings_as_of([bad_time], as_of=AS_OF)


def test_distinct_source_times_are_lifecycle_transitions_not_conflicts():
    active = listing(observation_id="active", status="ACTIVE")
    later_suspended = listing(
        observation_id="suspended", status="SUSPENDED",
        first_seen=AS_OF-timedelta(seconds=5), payload="b"*64,
    )
    result = listings_as_of([active, later_suspended], as_of=AS_OF)
    assert result.conflicted_listing_keys == ()
    assert len(result.observations) == 2
