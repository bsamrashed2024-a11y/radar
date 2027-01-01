from datetime import datetime, timedelta, timezone
import sqlite3

import pytest

from radar.db.migrations import apply_migrations
from radar.onchain.observations import (
    DataState, EventType, FinalityState, OnchainObservation,
)
from radar.onchain.store import (
    OnchainPersistenceError, list_observations_as_of, persist_observation,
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
