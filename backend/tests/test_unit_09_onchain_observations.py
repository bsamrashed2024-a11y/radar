from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from radar.onchain.observations import (
    DataState, EventType, FinalityState, ObservationValidationError,
    OnchainObservation,
)

BASE = datetime(2026, 1, 1, tzinfo=timezone.utc)
HASH_A = "0x" + "a" * 64
HASH_B = "0x" + "b" * 64
PAYLOAD = "c" * 64


def observation(**overrides):
    values = dict(
        chain_id="1", block_height=100, block_hash=HASH_A,
        transaction_hash=HASH_B, transaction_index=2, event_index=3,
        asset_id="eip155:1/erc20:0xToken", token_standard="ERC20",
        token_decimals=18, raw_amount=1234567890123456789,
        sender_address="0xsender", recipient_address="0xrecipient",
        event_type=EventType.TRANSFER,
        block_time=BASE, first_seen_at=BASE + timedelta(seconds=1),
        received_at=BASE + timedelta(seconds=2), ingested_at=BASE + timedelta(seconds=3),
        evaluated_at=BASE + timedelta(seconds=4), source_id="public-rpc",
        adapter_version="0.1.0", source_reference="fixture:tx/3",
        payload_sha256=PAYLOAD, finality=FinalityState.CONFIRMED,
        data_state=DataState.TEST_FIXTURE, origin="TEST_FIXTURE",
        completeness="COMPLETE", freshness="FRESH",
        limitations=("fixture_only",),
    )
    values.update(overrides)
    return OnchainObservation(**values)


def test_raw_amount_is_lossless_and_normalized_with_decimal():
    item = observation()
    assert item.raw_amount == 1234567890123456789
    assert item.normalized_amount == Decimal("1.234567890123456789")
    assert isinstance(item.normalized_amount, Decimal)
    assert item.as_dict()["usd_value"] is None


def test_idempotency_and_observation_identity_are_deterministic():
    first = observation()
    replay = observation()
    assert first.idempotency_key == replay.idempotency_key
    assert first.observation_id == replay.observation_id


def test_identity_is_chain_scoped():
    first = observation(chain_id="1")
    other_chain = observation(chain_id="10")
    assert first.observation_id != other_chain.observation_id
    assert first.idempotency_key != other_chain.idempotency_key


@pytest.mark.parametrize("field,value,error", [
    ("block_height", -1, "block_or_event_position_negative"),
    ("transaction_index", -1, "block_or_event_position_negative"),
    ("event_index", -1, "block_or_event_position_negative"),
    ("token_decimals", 37, "token_decimals_out_of_bounds"),
    ("raw_amount", -1, "raw_amount_negative"),
    ("raw_amount", 1.0, "raw_amount_must_be_integer"),
    ("block_hash", "0x1234", "block_hash_invalid"),
    ("transaction_hash", "0x1234", "transaction_hash_invalid"),
    ("payload_sha256", "not-a-hash", "payload_sha256_invalid"),
])
def test_malformed_numeric_and_hash_fields_fail_closed(field, value, error):
    with pytest.raises(ObservationValidationError, match=error):
        observation(**{field: value})


def test_naive_timestamps_are_rejected():
    with pytest.raises(ObservationValidationError, match="block_time_must_be_timezone_aware"):
        observation(block_time=datetime(2026, 1, 1))


def test_non_monotonic_timestamps_are_rejected():
    with pytest.raises(ObservationValidationError, match="observation_timestamps_not_monotonic"):
        observation(received_at=BASE - timedelta(seconds=1))


def test_fixture_cannot_be_mislabeled_as_live():
    with pytest.raises(ObservationValidationError, match="fixture_origin_state_mismatch"):
        observation(origin="LIVE")


def test_adapter_required_cannot_be_live():
    with pytest.raises(ObservationValidationError, match="adapter_required_cannot_be_live"):
        observation(data_state=DataState.ADAPTER_REQUIRED, origin="LIVE")


def test_point_in_time_availability_uses_ingestion_not_block_time_alone():
    item = observation()
    assert not item.available_as_of(BASE + timedelta(seconds=2))
    assert item.available_as_of(BASE + timedelta(seconds=3))
    assert not item.available_as_of(BASE + timedelta(seconds=2, microseconds=999999))


def test_reorg_state_is_preserved_and_not_represented_as_fresh_live_data():
    item = observation(finality=FinalityState.ORPHANED, data_state=DataState.LIVE, origin="LIVE")
    assert item.finality == FinalityState.ORPHANED
    assert item.freshness == "STALE"


def test_serialization_never_claims_wallet_identity_or_buy_sell_intent():
    payload = observation().as_dict()
    assert payload["wallet_identity_inferred"] is False
    assert payload["buy_sell_intent_inferred"] is False
    assert payload["interpretation"] == "UNCLASSIFIED_TRANSFER_EVIDENCE"
