from dataclasses import replace

import pytest

from radar.b05.onchain import (
    FinalityState,
    ObservationIdentity,
    RawTransferObservation,
    ReplayDisposition,
    classify_replay,
)


def identity(chain_id="eip155:1", transaction_hash="0xabc", event_locator="log:4"):
    return ObservationIdentity(chain_id, transaction_hash, event_locator)


def observation(**overrides):
    values = {
        "identity": identity(),
        "block_number": 123,
        "block_hash": "0xblock",
        "asset_id": "eip155:1/erc20:0xtoken",
        "amount_native": "12.3400",
        "source_id": "fixture-provider",
        "finality": FinalityState.PENDING_FINALITY,
    }
    values.update(overrides)
    return RawTransferObservation(**values)


def test_identity_is_deterministic_and_chain_scoped():
    first = identity()
    assert first.observation_id == identity().observation_id
    assert first.observation_id != identity(chain_id="eip155:5").observation_id
    assert first.observation_id != identity(event_locator="log:5").observation_id


@pytest.mark.parametrize(
    "values",
    [
        ("", "tx", "event"),
        ("chain", " ", "event"),
        (" chain ", "tx", "event"),
        ("chain", "tx", ""),
        ("chain\x00bad", "tx", "event"),
    ],
)
def test_identity_rejects_missing_or_unsafe_components(values):
    with pytest.raises(ValueError):
        ObservationIdentity(*values)


def test_block_hash_is_not_identity_so_reorg_revision_keeps_event_key():
    original = observation(block_hash="block-a")
    corrected = replace(original, block_hash="block-b", finality=FinalityState.PENDING_FINALITY)
    assert original.identity.observation_id == corrected.identity.observation_id
    assert original.fingerprint != corrected.fingerprint


@pytest.mark.parametrize("amount", ["-1", "NaN", "Infinity", "not-a-number", "", " 1.25 "])
def test_native_amount_rejects_invalid_values(amount):
    with pytest.raises(ValueError):
        observation(amount_native=amount)


def test_native_amount_requires_decimal_string_not_float():
    with pytest.raises(ValueError, match="native_amount_must_be_decimal_string"):
        observation(amount_native=1.25)


@pytest.mark.parametrize("block_number", [-1, True, 1.5])
def test_block_number_rejects_negative_bool_and_fractional(block_number):
    with pytest.raises(ValueError, match="invalid_block_number"):
        observation(block_number=block_number)


def test_raw_observation_does_not_infer_attribution_or_usd_value():
    record = observation()
    assert set(record.canonical_payload()) == {
        "identity", "block_number", "block_hash", "asset_id",
        "amount_native", "source_id", "finality",
    }
    assert "wallet_label" not in record.canonical_payload()
    assert "usd_value" not in record.canonical_payload()


def test_replay_is_idempotent_and_conflicts_are_not_overwritten():
    record = observation()
    assert classify_replay(None, record) is ReplayDisposition.NEW
    assert classify_replay(record.fingerprint, record) is ReplayDisposition.DUPLICATE
    changed = replace(record, amount_native="99")
    assert classify_replay(record.fingerprint, changed) is ReplayDisposition.CONFLICT


def test_replay_rejects_malformed_stored_fingerprint():
    with pytest.raises(ValueError, match="invalid_existing_fingerprint"):
        classify_replay("not-a-hash", observation())


def test_finality_states_are_explicit_and_distinct():
    assert {x.value for x in FinalityState} == {
        "PENDING_FINALITY", "FINALIZED", "REORGED_OR_ORPHANED"
    }
