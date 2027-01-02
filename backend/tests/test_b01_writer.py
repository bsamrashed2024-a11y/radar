import sqlite3
from uuid import uuid4

import pytest

from radar.db.migrations import reset_and_apply, apply_migrations
from radar.db.connection import open_connection
from radar.b01.liquidity import normalize_book, BookSession, VenueBookProfile
from radar.b01.writer import B01ObservationWriter, B01WriteRejected


def _seed(conn, market_type="spot"):
    now = "2026-12-27T00:00:00.000Z"
    conn.execute("INSERT INTO exchanges(id,ccxt_id,display_name,created_at) VALUES('binance','binance','Binance',?)", (now,))
    conn.execute("INSERT INTO data_sources(id,name,kind) VALUES('binance','Binance exchange','exchange')")
    conn.execute("INSERT INTO data_sources(id,name,kind) VALUES('bybit','Bybit exchange','exchange')")
    conn.execute("INSERT INTO source_status(source_id,status,updated_at) VALUES('binance','ok',?)", (now,))
    conn.execute("INSERT INTO source_status(source_id,status,updated_at) VALUES('bybit','ok',?)", (now,))
    conn.execute("INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('btc','BTC','Bitcoin',?,?)", (now,now))
    conn.execute("INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('usdt','USDT','Tether',?,?)", (now,now))
    conn.execute("""INSERT INTO markets(id,exchange_id,base_coin_id,quote_coin_id,symbol,market_type,created_at)
                    VALUES('market-1','binance','btc','usdt','BTC/USDT',?,?)""", (market_type,now))


@pytest.fixture
def writer_db(tmp_path):
    path = tmp_path / "writer.db"
    reset_and_apply(str(path))
    conn = open_connection(path)
    _seed(conn)
    yield conn
    conn.close()


def test_orderbook_writer_persists_exact_decimal_levels(writer_db):
    writer = B01ObservationWriter(writer_db)
    profile = VenueBookProfile("test-v1", lambda old, new: int(new) == int(old) + 1,
        lambda snap, diff: int(diff) >= int(snap), lambda book, checksum: checksum == "ok")
    session = BookSession("market-1", "binance", "epoch-a", profile)
    session.accept_snapshot("101", [("100.0000000001", "2.0000000003")],
                            [("101.0000000001", "3.0000000004")], checksum="ok")
    obs_id = writer.write_orderbook(
        market_id="market-1", source_id="binance", connection_epoch="epoch-a",
        sequence_id="101", session=session, source_ts=None,
        received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z",
        profile_version="test-v1", contract_version="b01-v1",
        observation_kind="SNAPSHOT", connection_health="CONNECTED",
    )
    row = writer_db.execute(
        "SELECT top_bid_price,top_ask_price,integrity_status,data_state FROM orderbook_observations WHERE observation_id=?",
        (obs_id,),
    ).fetchone()
    assert row["top_bid_price"] == "100.0000000001"
    assert row["top_ask_price"] == "101.0000000001"
    assert row["integrity_status"] == "SYNCED"
    assert row["data_state"] == "PARTIAL"
    assert writer_db.execute(
        "SELECT COUNT(*) FROM orderbook_observation_levels WHERE observation_id=?", (obs_id,)
    ).fetchone()[0] == 2
    state = writer_db.execute(
        "SELECT connection_health,integrity_status,last_sequence_id FROM orderbook_stream_state "
        "WHERE market_id='market-1' AND source_id='binance' AND metric_id='orderbook'"
    ).fetchone()
    assert tuple(state) == ("CONNECTED", "SYNCED", "101")
    with pytest.raises(B01WriteRejected, match="duplicate_observation_identity"):
        writer.write_orderbook(
            market_id="market-1", source_id="binance", connection_epoch="epoch-a",
            sequence_id="101", session=session, source_ts=None,
            received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z",
            profile_version="test-v1", contract_version="b01-v1",
            observation_kind="SNAPSHOT", connection_health="CONNECTED",
        )


def test_writer_rejects_fixture_origin(writer_db):
    writer = B01ObservationWriter(writer_db)
    profile = VenueBookProfile("test-v1", lambda old, new: int(new) == int(old) + 1,
        lambda snap, diff: int(diff) >= int(snap), lambda book, checksum: checksum == "ok")
    session = BookSession("market-1", "binance", "e", profile)
    session.accept_snapshot("1", [("100","1")], [("101","1")], checksum="ok")
    with pytest.raises(Exception, match="non_live_origin"):
        writer.write_orderbook(
            market_id="market-1", source_id="binance", connection_epoch="e",
            sequence_id="1", session=session, source_ts=None, received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z",
            profile_version="p1", contract_version="c1",
            observation_kind="SNAPSHOT", connection_health="CONNECTED",
            origin="TEST_FIXTURE", data_state="TEST_FIXTURE",
        )


def test_writer_rejects_derivatives_data_in_spot_market(writer_db):
    from radar.b01.derivatives import FundingObservation
    writer = B01ObservationWriter(writer_db)
    with pytest.raises(B01WriteRejected, match="derivatives_market_required"):
        writer.write_funding(
            market_id="market-1", source_id="binance", connection_epoch="e", sequence_id="1",
            observation=FundingObservation.parse("0.001"), source_ts=None,
            received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z", profile_version="p1", contract_version="c1",
            rate_kind="SETTLED",
        )


@pytest.fixture
def derivatives_writer_db(tmp_path):
    path = tmp_path / "derivatives-writer.db"
    reset_and_apply(str(path))
    conn = open_connection(path)
    _seed(conn, market_type="swap")
    yield conn
    conn.close()


def test_derivatives_writer_persists_semantics_and_rejects_replay(derivatives_writer_db):
    from radar.b01.derivatives import FundingObservation, OpenInterestObservation
    writer = B01ObservationWriter(derivatives_writer_db)
    common = dict(market_id="market-1", source_id="binance", connection_epoch="epoch-d",
                  sequence_id="seq-1", source_ts=None, received_at="2026-12-27T00:00:00Z",
                  as_of="2026-12-27T00:00:01Z", profile_version="profile-v1",
                  contract_version="b01-v1")
    funding = FundingObservation.parse("0.0001", 28800, "SIMPLE_PER_INTERVAL")
    funding_id = writer.write_funding(**common, observation=funding, rate_kind="SETTLED")
    row = derivatives_writer_db.execute(
        "SELECT funding_rate_decimal,funding_interval_seconds,funding_convention,data_state,rate_kind "
        "FROM funding_observations WHERE observation_id=?", (funding_id,)
    ).fetchone()
    assert tuple(row) == ("0.0001", 28800, "SIMPLE_PER_INTERVAL", "PARTIAL", "SETTLED")
    with pytest.raises(B01WriteRejected, match="duplicate_observation_identity"):
        writer.write_funding(**common, observation=funding, rate_kind="SETTLED")
    predicted_id = writer.write_funding(
        **{**common, "sequence_id": "seq-predicted"}, observation=funding, rate_kind="PREDICTED"
    )
    assert derivatives_writer_db.execute(
        "SELECT rate_kind FROM funding_observations WHERE observation_id=?", (predicted_id,)
    ).fetchone()["rate_kind"] == "PREDICTED"

    oi = OpenInterestObservation.parse("123.4500", "CONTRACTS", "9000", "USDT")
    untyped_oi = OpenInterestObservation.parse("123.4500", "OTHER", "9000")
    untyped_id = writer.write_open_interest(
        **{**common, "sequence_id":"seq-oi-untyped"}, observation=untyped_oi,
        comparability_key={"unit": "OTHER"},
    )
    untyped_row = derivatives_writer_db.execute(
        "SELECT provider_notional_decimal,notional_currency FROM open_interest_observations "
        "WHERE observation_id=?", (untyped_id,)
    ).fetchone()
    assert tuple(untyped_row) == ("9000", None)
    oi_id = writer.write_open_interest(**{**common, "sequence_id":"seq-2"}, observation=oi,
                                        comparability_key={"metric_id":"open_interest","unit":"CONTRACTS"})
    row = derivatives_writer_db.execute(
        "SELECT raw_value_decimal,raw_unit,provider_notional_decimal,notional_currency "
        "FROM open_interest_observations WHERE observation_id=?", (oi_id,)
    ).fetchone()
    assert tuple(row) == ("123.45", "CONTRACTS", "9000", "USDT")

    ls_id = writer.write_long_short(
        **{**common, "sequence_id":"seq-3"}, long_pct="60", short_pct="40", ratio="1.5",
        population_definition="accounts", time_window_seconds=3600,
    )
    assert derivatives_writer_db.execute(
        "SELECT population_definition,time_window_seconds FROM long_short_observations "
        "WHERE observation_id=?", (ls_id,)
    ).fetchone()["population_definition"] == "accounts"

    event_id = writer.write_liquidation(
        market_id="market-1", source_id="binance", connection_epoch="epoch-d",
        provider_event_id="evt-1", dedupe_key="provider:market-1:evt-1",
        source_event_ts="2026-12-27T00:00:00Z", received_at="2026-12-27T00:00:01Z",
        side="LONG", amount="2.5", amount_unit="CONTRACTS",
        dedupe_method_version="provider-id-v1", profile_version="profile-v1",
        contract_version="b01-v1",
    )
    assert derivatives_writer_db.execute(
        "SELECT side,amount_decimal,provider_event_id FROM liquidation_events WHERE event_id=?",
        (event_id,)
    ).fetchone()["provider_event_id"] == "evt-1"
    with pytest.raises(B01WriteRejected, match="duplicate_observation_identity"):
        writer.write_liquidation(
            market_id="market-1", source_id="binance", connection_epoch="epoch-d",
            provider_event_id="evt-1", dedupe_key="provider:market-1:evt-1",
            source_event_ts="2026-12-27T00:00:00Z", received_at="2026-12-27T00:00:01Z",
            side="LONG", amount="2.5", amount_unit="CONTRACTS",
            dedupe_method_version="provider-id-v1", profile_version="profile-v1",
            contract_version="b01-v1",
        )


@pytest.mark.parametrize("next_funding_ts", [
    "2026-12-27T08:00:00",
    "2026-12-27T11:00:00+03:00",
    "not-a-timestamp",
])
def test_funding_writer_rejects_invalid_next_funding_timestamp(
    derivatives_writer_db, next_funding_ts
):
    from radar.b01.derivatives import FundingObservation

    writer = B01ObservationWriter(derivatives_writer_db)
    observation = FundingObservation.parse(
        "0.0001", 28800, "SIMPLE_PER_INTERVAL", next_funding_ts
    )
    with pytest.raises(B01WriteRejected, match="invalid_next_funding_ts"):
        writer.write_funding(
            market_id="market-1", source_id="binance",
            connection_epoch="epoch-funding", sequence_id="invalid-next-funding",
            observation=observation, source_ts=None,
            received_at="2026-12-27T00:00:00Z",
            as_of="2026-12-27T00:00:01Z",
            profile_version="profile-v1", contract_version="b01-v1",
            rate_kind="PREDICTED",
        )
    assert derivatives_writer_db.execute(
        "SELECT COUNT(*) FROM funding_observations"
    ).fetchone()[0] == 0


def test_funding_writer_persists_valid_utc_next_funding_timestamp(derivatives_writer_db):
    from radar.b01.derivatives import FundingObservation

    writer = B01ObservationWriter(derivatives_writer_db)
    observation = FundingObservation.parse(
        "0.0001", 28800, "SIMPLE_PER_INTERVAL", "2026-12-27T08:00:00Z"
    )
    observation_id = writer.write_funding(
        market_id="market-1", source_id="binance",
        connection_epoch="epoch-funding", sequence_id="valid-next-funding",
        observation=observation, source_ts=None,
        received_at="2026-12-27T00:00:00Z",
        as_of="2026-12-27T00:00:01Z",
        profile_version="profile-v1", contract_version="b01-v1",
        rate_kind="PREDICTED",
    )
    row = derivatives_writer_db.execute(
        "SELECT next_funding_ts FROM funding_observations WHERE observation_id=?",
        (observation_id,),
    ).fetchone()
    assert row["next_funding_ts"] == "2026-12-27T08:00:00Z"


def test_stream_state_separates_connection_and_integrity(derivatives_writer_db):
    writer = B01ObservationWriter(derivatives_writer_db)
    writer.write_stream_state(
        market_id="market-1", source_id="binance", metric_id="funding",
        connection_epoch="epoch-d", connection_health="RATE_LIMITED",
        integrity_status="STALE", last_sequence_id="s-10", last_source_ts=None,
        reason_code="http_429", updated_at="2026-12-27T00:00:00Z",
    )
    row = derivatives_writer_db.execute(
        "SELECT connection_health,integrity_status,reason_code FROM orderbook_stream_state "
        "WHERE metric_id='funding'"
    ).fetchone()
    assert tuple(row) == ("RATE_LIMITED", "STALE", "http_429")


def test_writer_rejects_mismatched_profile_version(writer_db):
    writer = B01ObservationWriter(writer_db)
    profile = VenueBookProfile("profile-v1", lambda old,new: True,
        lambda snap,diff: True, lambda book,checksum: None)
    session = BookSession("market-1", "binance", "e", profile)
    session.accept_snapshot("1", [("100","1")], [("101","1")])
    with pytest.raises(B01WriteRejected, match="exchange_profile_version_mismatch"):
        writer.write_orderbook(
            market_id="market-1", source_id="binance", connection_epoch="e",
            sequence_id="1", session=session, source_ts=None, received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z",
            profile_version="different", contract_version="c1",
            observation_kind="SNAPSHOT", connection_health="CONNECTED",
        )


def test_writer_rejects_invalid_long_short_window(derivatives_writer_db):
    writer = B01ObservationWriter(derivatives_writer_db)
    with pytest.raises(B01WriteRejected, match="invalid_long_short_time_window"):
        writer.write_long_short(
            market_id="market-1", source_id="binance", connection_epoch="e", sequence_id="1",
            long_pct="50", short_pct="50", ratio="1", population_definition="accounts",
            source_ts=None, received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z", profile_version="p1",
            contract_version="c1", time_window_seconds=-1,
        )


def test_writer_rejects_source_from_different_exchange(writer_db):
    writer = B01ObservationWriter(writer_db)
    profile = VenueBookProfile("profile-v1", lambda old,new: True,
        lambda snap,diff: True, lambda book,checksum: None)
    session = BookSession("market-1", "bybit", "epoch", profile)
    session.accept_snapshot("1", [("100","1")], [("101","1")])
    with pytest.raises(B01WriteRejected, match="market_source_exchange_mismatch"):
        writer.write_orderbook(
            market_id="market-1", source_id="bybit", connection_epoch="epoch",
            sequence_id="1", session=session, source_ts=None, received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z",
            profile_version="profile-v1", contract_version="c1",
            observation_kind="SNAPSHOT", connection_health="CONNECTED",
        )


def test_leverage_writer_persists_reported_computed_and_unavailable_states(derivatives_writer_db):
    writer = B01ObservationWriter(
        derivatives_writer_db, freshness_policies={"test-policy-v1": {"binance": 60}}
    )
    common = dict(
        market_id="market-1", source_id="binance", connection_epoch="epoch-l",
        source_ts=None, received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z",
        profile_version="profile-v1", contract_version="b01-v1",
    )
    reported_id = writer.write_leverage(
        **common, sequence_id="reported-1", status="VENUE_REPORTED", value="3",
        input_source_ids=["binance"],
    )
    reported = derivatives_writer_db.execute(
        "SELECT status,value_decimal,input_source_ids_json,formula_id,formula_version "
        "FROM leverage_observations WHERE observation_id=?", (reported_id,)
    ).fetchone()
    assert tuple(reported) == ("VENUE_REPORTED", "3", '["binance"]', None, None)

    computed_id = writer.write_leverage(
        **common, sequence_id="computed-1", status="COMPUTED", value="5",
        input_source_ids=["binance"], formula_id="margin-ratio", formula_version="1",
        freshness_policy_id="test-policy-v1",
        source_timestamps={"binance": "2026-12-27T00:00:00Z"},
    )
    computed = derivatives_writer_db.execute(
        "SELECT status,value_decimal,formula_id,formula_version,freshness_policy_id,freshness_evidence_json "
        "FROM leverage_observations WHERE observation_id=?", (computed_id,)
    ).fetchone()
    assert tuple(computed)[:5] == ("COMPUTED", "5", "margin-ratio", "1", "test-policy-v1")
    assert '"age_seconds":1.0' in computed["freshness_evidence_json"]

    unavailable_id = writer.write_leverage(
        **common, sequence_id="unavailable-1", status="UNAVAILABLE", value=None,
        reason_code="venue_leverage_adapter_missing",
    )
    unavailable = derivatives_writer_db.execute(
        "SELECT status,value_decimal,reason_code FROM leverage_observations "
        "WHERE observation_id=?", (unavailable_id,)
    ).fetchone()
    assert tuple(unavailable) == ("UNAVAILABLE", None, "venue_leverage_adapter_missing")


def test_leverage_writer_rejects_computed_value_with_stale_inputs(derivatives_writer_db):
    writer = B01ObservationWriter(
        derivatives_writer_db, freshness_policies={"test-policy-v1": {"binance": 30}}
    )
    with pytest.raises(B01WriteRejected, match="computed_leverage_inputs_stale"):
        writer.write_leverage(
            market_id="market-1", source_id="binance", connection_epoch="e",
            sequence_id="s1", status="COMPUTED", value="4", input_source_ids=["binance"],
            formula_id="f1", formula_version="1", freshness_policy_id="test-policy-v1",
            source_timestamps={"binance": "2026-12-26T23:59:00Z"},
                source_ts=None, received_at="2026-12-27T00:00:00Z",
            as_of="2026-12-27T00:00:01Z", profile_version="p1", contract_version="c1",
        )


def test_leverage_writer_rejects_computed_value_without_freshness_policy(derivatives_writer_db):
    writer = B01ObservationWriter(derivatives_writer_db)
    with pytest.raises(B01WriteRejected, match="computed_leverage_freshness_policy_unapproved"):
        writer.write_leverage(
            market_id="market-1", source_id="binance", connection_epoch="e",
            sequence_id="s2", status="COMPUTED", value="4", input_source_ids=["binance"],
            formula_id="f1", formula_version="1", freshness_policy_id="test-policy-v1",
            source_timestamps={"binance": "2026-12-27T00:00:00Z"},
            source_ts=None, received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z",
            profile_version="p1", contract_version="c1",
        )


@pytest.mark.parametrize("source_timestamp", [
    "2026-12-27T00:00:00",
    "2026-12-27T03:00:00+03:00",
])
def test_leverage_writer_rejects_non_utc_input_timestamps(derivatives_writer_db, source_timestamp):
    writer = B01ObservationWriter(
        derivatives_writer_db, freshness_policies={"test-policy-v1": {"binance": 60}}
    )
    with pytest.raises(B01WriteRejected, match="invalid_leverage_source_timestamp"):
        writer.write_leverage(
            market_id="market-1", source_id="binance", connection_epoch="e",
            sequence_id="s-invalid-ts", status="COMPUTED", value="4",
            input_source_ids=["binance"], formula_id="f1", formula_version="1",
            freshness_policy_id="test-policy-v1",
            source_timestamps={"binance": source_timestamp},
            source_ts=None, received_at="2026-12-27T00:00:00Z",
            as_of="2026-12-27T00:00:01Z", profile_version="p1", contract_version="c1",
        )


def test_leverage_writer_rejects_future_input_timestamp(derivatives_writer_db):
    writer = B01ObservationWriter(
        derivatives_writer_db, freshness_policies={"test-policy-v1": {"binance": 30}}
    )
    with pytest.raises(B01WriteRejected, match="leverage_input_timestamp_in_future"):
        writer.write_leverage(
            market_id="market-1", source_id="binance", connection_epoch="e",
            sequence_id="s3", status="COMPUTED", value="4", input_source_ids=["binance"],
            formula_id="f1", formula_version="1", freshness_policy_id="test-policy-v1",
            source_timestamps={"binance": "2026-12-27T00:00:02Z"},
            source_ts=None, received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z",
            profile_version="p1", contract_version="c1",
        )


def test_migration_008_does_not_guess_existing_funding_rate_kind():
    conn = sqlite3.connect(":memory:", isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute(
        """CREATE TABLE schema_version (
             version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL, description TEXT
           )"""
    )
    schema_dir = __import__("pathlib").Path(__file__).resolve().parents[1] / "radar" / "db" / "schema" / "sqlite"
    for version in range(1, 8):
        path = next(schema_dir.glob(f"{version:03d}_*.sql"))
        conn.executescript(path.read_text(encoding="utf-8"))
        conn.execute(
            "INSERT INTO schema_version(version,applied_at,description) VALUES(?,?,?)",
            (version, "2026-12-27T00:00:00Z", path.name),
        )
    _seed(conn, market_type="swap")
    conn.execute(
        """INSERT INTO funding_observations(
            observation_id,market_id,source_id,connection_epoch,sequence_id,source_ts,
            received_at,as_of,funding_rate_decimal,funding_interval_seconds,next_funding_ts,
            funding_convention,exchange_profile_version,contract_version,origin,data_state)
           VALUES('legacy-funding','market-1','binance','epoch','seq',NULL,?,?, '0.0001',
                  28800,NULL,'SIMPLE_PER_INTERVAL','profile-v1','b01-v1','LIVE','PARTIAL')""",
        ("2026-12-27T00:00:00Z", "2026-12-27T00:00:01Z"),
    )
    assert apply_migrations(conn) == [8, 9, 10, 11, 12, 13, 14, 15, 16, 17]
    row = conn.execute(
        "SELECT rate_kind FROM funding_observations WHERE observation_id='legacy-funding'"
    ).fetchone()
    assert row["rate_kind"] == "UNCLASSIFIED"
    conn.close()


def test_orderbook_writer_rolls_back_observation_when_level_insert_fails(writer_db):
    writer = B01ObservationWriter(writer_db)
    profile = VenueBookProfile("test-v1", lambda old, new: int(new) == int(old) + 1,
        lambda snap, diff: int(diff) >= int(snap), lambda book, checksum: checksum == "ok")
    session = BookSession("market-1", "binance", "epoch-rollback", profile)
    session.accept_snapshot("101", [("100", "2")], [("101", "3")], checksum="ok")
    writer_db.execute(
        """CREATE TRIGGER reject_orderbook_level BEFORE INSERT ON orderbook_observation_levels
           BEGIN SELECT RAISE(ABORT, 'injected_level_write_failure'); END"""
    )
    with pytest.raises(sqlite3.IntegrityError, match="injected_level_write_failure"):
        writer.write_orderbook(
            market_id="market-1", source_id="binance", connection_epoch="epoch-rollback",
            sequence_id="101", session=session, source_ts=None,
            received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z",
            profile_version="test-v1", contract_version="b01-v1",
            observation_kind="SNAPSHOT", connection_health="CONNECTED",
        )
    assert writer_db.execute("SELECT COUNT(*) FROM orderbook_observations").fetchone()[0] == 0
    assert writer_db.execute("SELECT COUNT(*) FROM orderbook_observation_levels").fetchone()[0] == 0
    assert writer_db.execute("SELECT COUNT(*) FROM orderbook_stream_state").fetchone()[0] == 0


def test_long_short_writer_rejects_zero_ratio(derivatives_writer_db):
    writer = B01ObservationWriter(derivatives_writer_db)
    with pytest.raises(ValueError):
        writer.write_long_short(
            market_id="market-1", source_id="binance", connection_epoch="e", sequence_id="zero-ratio",
            long_pct="50", short_pct="50", ratio="0", population_definition="accounts",
            source_ts=None, received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z",
            profile_version="p1", contract_version="c1", time_window_seconds=3600,
        )


def test_liquidation_writer_rejects_zero_amount(derivatives_writer_db):
    writer = B01ObservationWriter(derivatives_writer_db)
    with pytest.raises(ValueError):
        writer.write_liquidation(
            market_id="market-1", source_id="binance", connection_epoch="e",
            provider_event_id="zero-amount", dedupe_key="provider:market-1:zero-amount",
            source_event_ts="2026-12-27T00:00:00Z", received_at="2026-12-27T00:00:01Z",
            side="LONG", amount="0", amount_unit="CONTRACTS",
            dedupe_method_version="provider-id-v1", profile_version="p1",
            contract_version="c1",
        )


@pytest.mark.parametrize("value", [
    "2026-12-27T00:00:00",
    "2026-12-27T00:00:00+03:00",
    "not-a-timestamp",
])
def test_writer_rejects_naive_non_utc_or_invalid_observation_timestamps(writer_db, value):
    writer = B01ObservationWriter(writer_db)
    with pytest.raises(B01WriteRejected, match="invalid_updated_at"):
        writer.write_stream_state(
            market_id="market-1", source_id="binance", metric_id="funding",
            connection_epoch="epoch", connection_health="CONNECTED",
            integrity_status="SYNCED", last_sequence_id="1", last_source_ts=None,
            reason_code=None, updated_at=value,
        )


def test_writer_rejects_naive_optional_source_timestamp(writer_db):
    writer = B01ObservationWriter(writer_db)
    profile = VenueBookProfile("test-v1", lambda old, new: int(new) == int(old) + 1,
        lambda snap, diff: int(diff) >= int(snap), lambda book, checksum: checksum == "ok")
    session = BookSession("market-1", "binance", "epoch-ts", profile)
    session.accept_snapshot("101", [("100", "1")], [("101", "1")], checksum="ok")
    with pytest.raises(B01WriteRejected, match="invalid_source_ts"):
        writer.write_orderbook(
            market_id="market-1", source_id="binance", connection_epoch="epoch-ts",
            sequence_id="101", session=session, source_ts="2026-12-27T00:00:00",
            received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z",
            profile_version="test-v1", contract_version="b01-v1",
            observation_kind="SNAPSHOT", connection_health="CONNECTED",
        )



def test_orderbook_writer_rolls_back_observation_and_levels_when_stream_state_write_fails(writer_db):
    writer = B01ObservationWriter(writer_db)
    profile = VenueBookProfile("test-v1", lambda old, new: int(new) == int(old) + 1,
        lambda snap, diff: int(diff) >= int(snap), lambda book, checksum: checksum == "ok")
    session = BookSession("market-1", "binance", "epoch-stream-rollback", profile)
    session.accept_snapshot("101", [("100", "2")], [("101", "3")], checksum="ok")
    writer_db.execute(
        """CREATE TRIGGER reject_orderbook_stream_state BEFORE INSERT ON orderbook_stream_state
           BEGIN SELECT RAISE(ABORT, 'injected_stream_state_write_failure'); END"""
    )

    with pytest.raises(sqlite3.IntegrityError, match="injected_stream_state_write_failure"):
        writer.write_orderbook(
            market_id="market-1", source_id="binance", connection_epoch="epoch-stream-rollback",
            sequence_id="101", session=session, source_ts=None,
            received_at="2026-12-27T00:00:00Z", as_of="2026-12-27T00:00:01Z",
            profile_version="test-v1", contract_version="b01-v1",
            observation_kind="SNAPSHOT", connection_health="CONNECTED",
        )

    assert writer_db.execute("SELECT COUNT(*) FROM orderbook_observations").fetchone()[0] == 0
    assert writer_db.execute("SELECT COUNT(*) FROM orderbook_observation_levels").fetchone()[0] == 0
    assert writer_db.execute("SELECT COUNT(*) FROM orderbook_stream_state").fetchone()[0] == 0


def test_liquidation_provider_event_replay_is_rejected_across_connection_epochs(derivatives_writer_db):
    writer = B01ObservationWriter(derivatives_writer_db)
    common = dict(
        market_id="market-1", source_id="binance", provider_event_id="provider-event-42",
        dedupe_key="provider:market-1:provider-event-42",
        source_event_ts="2026-12-27T00:00:00Z", side="LONG", amount="2.5",
        amount_unit="CONTRACTS", dedupe_method_version="provider-id-v1",
        profile_version="profile-v1", contract_version="b01-v1",
    )
    first_id = writer.write_liquidation(
        **common, connection_epoch="epoch-before-reconnect",
        received_at="2026-12-27T00:00:01Z",
    )
    with pytest.raises(B01WriteRejected, match="duplicate_observation_identity"):
        writer.write_liquidation(
            **common, connection_epoch="epoch-after-reconnect",
            received_at="2026-12-27T00:00:02Z",
        )

    rows = derivatives_writer_db.execute(
        "SELECT event_id,connection_epoch,provider_event_id FROM liquidation_events"
    ).fetchall()
    assert len(rows) == 1
    assert tuple(rows[0]) == (first_id, "epoch-before-reconnect", "provider-event-42")


def test_liquidation_provider_event_identity_is_scoped_to_market(derivatives_writer_db):
    writer = B01ObservationWriter(derivatives_writer_db)
    now = "2026-12-27T00:00:00.000Z"
    derivatives_writer_db.execute(
        """INSERT INTO markets(id,exchange_id,base_coin_id,quote_coin_id,symbol,market_type,created_at)
           VALUES('market-2','binance','btc','usdt','BTC/USDT:USDT','swap',?)""",
        (now,),
    )
    common = dict(
        source_id="binance", provider_event_id="same-provider-id",
        source_event_ts="2026-12-27T00:00:00Z", received_at="2026-12-27T00:00:01Z",
        side="SHORT", amount="1", amount_unit="CONTRACTS",
        dedupe_method_version="provider-id-v1", profile_version="profile-v1",
        contract_version="b01-v1",
    )
    first_id = writer.write_liquidation(
        **common, market_id="market-1", connection_epoch="epoch-1",
        dedupe_key="provider:market-1:same-provider-id",
    )
    second_id = writer.write_liquidation(
        **common, market_id="market-2", connection_epoch="epoch-1",
        dedupe_key="provider:market-2:same-provider-id",
    )

    rows = derivatives_writer_db.execute(
        "SELECT event_id,market_id,provider_event_id FROM liquidation_events ORDER BY market_id"
    ).fetchall()
    assert [tuple(row) for row in rows] == [
        (first_id, "market-1", "same-provider-id"),
        (second_id, "market-2", "same-provider-id"),
    ]
