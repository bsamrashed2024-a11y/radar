from datetime import datetime, timedelta, timezone
import sqlite3

import pytest

from radar.db.migrations import apply_migrations
from radar.onchain.observations import (
    DataState, EventType, FinalityState, OnchainObservation,
)
from radar.onchain.store import (
    OnchainPersistenceError, list_observations_as_of, persist_observation,
    record_finality_event,
)

BASE = datetime(2026, 1, 1, tzinfo=timezone.utc)


def item(**overrides):
    values = dict(
        chain_id="1", block_height=100, block_hash="0x" + "a" * 64,
        transaction_hash="0x" + "b" * 64, transaction_index=2, event_index=3,
        asset_id="eip155:1/erc20:0xToken", token_standard="ERC20",
        token_decimals=18, raw_amount=1234567890123456789,
        sender_address="0xsender", recipient_address="0xrecipient",
        event_type=EventType.TRANSFER, block_time=BASE,
        first_seen_at=BASE + timedelta(seconds=1),
        received_at=BASE + timedelta(seconds=2),
        ingested_at=BASE + timedelta(seconds=3),
        evaluated_at=BASE + timedelta(seconds=4),
        source_id="fixture-rpc", adapter_version="test-1",
        source_reference="fixture:tx/3", payload_sha256="c" * 64,
        finality=FinalityState.CONFIRMED, data_state=DataState.TEST_FIXTURE,
        origin="TEST_FIXTURE", completeness="COMPLETE", freshness="FRESH",
        limitations=("fixture_only",),
    )
    values.update(overrides)
    return OnchainObservation(**values)


def database():
    conn = sqlite3.connect(":memory:", isolation_level=None)
    conn.row_factory = sqlite3.Row
    apply_migrations(conn)
    return conn


def test_migration_015_is_additive_and_idempotent():
    conn = database()
    assert conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='onchain_observations'"
    ).fetchone()
    assert apply_migrations(conn) == []
    conn.close()


def test_persistence_is_exactly_idempotent_and_lossless():
    conn = database()
    observation = item()
    assert persist_observation(conn, observation) == "INSERTED"
    assert persist_observation(conn, observation) == "UNCHANGED"
    row = conn.execute(
        "SELECT raw_amount, normalized_amount FROM onchain_observations"
    ).fetchone()
    assert tuple(row) == ("1234567890123456789", "1.234567890123456789")
    assert conn.execute("SELECT COUNT(*) FROM onchain_observations").fetchone()[0] == 1
    conn.close()


def test_same_idempotency_identity_with_changed_evidence_fails_closed():
    conn = database()
    observation = item()
    persist_observation(conn, observation)
    changed = item(raw_amount=7)
    with pytest.raises(OnchainPersistenceError, match="onchain_idempotency_payload_conflict"):
        persist_observation(conn, changed)
    conn.close()


def test_as_of_reader_excludes_records_not_yet_ingested():
    conn = database()
    persist_observation(conn, item())
    assert list_observations_as_of(conn, as_of=BASE + timedelta(seconds=2)) == []
    rows = list_observations_as_of(conn, as_of=BASE + timedelta(seconds=3))
    assert len(rows) == 1
    assert rows[0]["raw_amount"] == "1234567890123456789"
    conn.close()


def test_as_of_filters_and_limit_are_validated():
    conn = database()
    persist_observation(conn, item())
    assert list_observations_as_of(
        conn, as_of=BASE + timedelta(seconds=5), chain_id="10"
    ) == []
    with pytest.raises(OnchainPersistenceError, match="limit_out_of_bounds"):
        list_observations_as_of(conn, as_of=BASE, limit=0)
    with pytest.raises(OnchainPersistenceError, match="as_of_must_be_timezone_aware"):
        list_observations_as_of(conn, as_of=datetime(2026, 1, 1))
    conn.close()


def finality_event(observation, **overrides):
    values = dict(
        observation_id=observation.observation_id,
        previous_finality="CONFIRMED", new_finality="ORPHANED",
        block_hash=observation.block_hash,
        canonical_block_hash="0x" + "d" * 64,
        observed_at=BASE + timedelta(seconds=5),
        source_id="fixture-rpc", source_reference="fixture:reorg-check",
        evidence_sha256="e" * 64, reason="provider canonical block hash differs",
    )
    values.update(overrides)
    return values


def test_migration_016_adds_append_only_finality_event_table():
    conn = database()
    assert conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='onchain_finality_events'"
    ).fetchone()
    assert apply_migrations(conn) == []
    conn.close()


def test_reorg_event_is_append_only_idempotent_and_visible_only_as_of():
    conn = database()
    observation = item()
    persist_observation(conn, observation)
    event = finality_event(observation)
    assert record_finality_event(conn, **event) == "INSERTED"
    assert record_finality_event(conn, **event) == "UNCHANGED"
    before = list_observations_as_of(conn, as_of=BASE + timedelta(seconds=4))
    assert before[0]["effective_finality"] == "CONFIRMED"
    assert before[0]["reorg_detected"] is False
    after = list_observations_as_of(conn, as_of=BASE + timedelta(seconds=5))
    assert after[0]["finality"] == "CONFIRMED"  # immutable original observation
    assert after[0]["effective_finality"] == "ORPHANED"
    assert after[0]["reorg_detected"] is True
    assert after[0]["freshness"] == "STALE"
    assert conn.execute("SELECT COUNT(*) FROM onchain_finality_events").fetchone()[0] == 1
    conn.close()


def test_finality_advance_requires_same_canonical_block_and_correct_previous_state():
    conn = database()
    observation = item(finality=FinalityState.PROVISIONAL)
    persist_observation(conn, observation)
    event = finality_event(
        observation, previous_finality="PROVISIONAL", new_finality="CONFIRMED",
        canonical_block_hash=observation.block_hash,
        reason="configured confirmation depth observed",
    )
    assert record_finality_event(conn, **event) == "INSERTED"
    with pytest.raises(OnchainPersistenceError, match="previous_state_mismatch"):
        record_finality_event(conn, **{
            **event, "previous_finality": "PROVISIONAL",
            "new_finality": "FINALIZED", "observed_at": BASE + timedelta(seconds=6),
        })
    conn.close()


def test_orphan_requires_hash_mismatch_and_is_terminal():
    conn = database()
    observation = item()
    persist_observation(conn, observation)
    with pytest.raises(OnchainPersistenceError, match="orphan_requires_canonical_hash_mismatch"):
        record_finality_event(conn, **finality_event(
            observation, canonical_block_hash=observation.block_hash,
        ))
    event = finality_event(observation)
    record_finality_event(conn, **event)
    with pytest.raises(OnchainPersistenceError, match="previous_state_mismatch|transition_not_allowed"):
        record_finality_event(conn, **finality_event(
            observation, previous_finality="ORPHANED", new_finality="FINALIZED",
            canonical_block_hash=observation.block_hash,
            observed_at=BASE + timedelta(seconds=6),
        ))
    conn.close()


def test_finality_event_rejects_unknown_observation_and_block_hash_mismatch():
    conn = database()
    observation = item()
    with pytest.raises(OnchainPersistenceError, match="observation_not_found"):
        record_finality_event(conn, **finality_event(observation))
    persist_observation(conn, observation)
    with pytest.raises(OnchainPersistenceError, match="finality_event_block_hash_mismatch"):
        record_finality_event(conn, **finality_event(
            observation, block_hash="0x" + "f" * 64,
        ))
    conn.close()


def test_finality_event_cannot_predate_observation_ingestion():
    conn = database()
    observation = item()
    persist_observation(conn, observation)
    with pytest.raises(OnchainPersistenceError, match="finality_event_before_observation_ingested"):
        record_finality_event(conn, **finality_event(
            observation, observed_at=BASE + timedelta(seconds=2),
        ))
    conn.close()


@pytest.mark.parametrize("field,value", [
    ("previous_finality", []),
    ("new_finality", []),
])
def test_finality_event_rejects_non_string_states(field, value):
    conn = database()
    observation = item()
    persist_observation(conn, observation)
    with pytest.raises(OnchainPersistenceError, match="finality_invalid"):
        record_finality_event(conn, **finality_event(observation, **{field: value}))
    conn.close()
