import pytest

from radar.db.connection import open_connection
from radar.db.migrations import reset_and_apply
from radar.b01.read_service import B01ReadRejected, B01ReadService


def _seed(conn):
    now = "2026-12-29T00:00:00.000Z"
    conn.execute(
        "INSERT INTO exchanges(id,ccxt_id,display_name,created_at) VALUES('binance','binance','Binance',?)",
        (now,),
    )
    conn.execute(
        "INSERT INTO data_sources(id,name,kind) VALUES('binance','Binance exchange','exchange')"
    )
    conn.execute(
        "INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('btc','BTC','Bitcoin',?,?)",
        (now, now),
    )
    conn.execute(
        "INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('usdt','USDT','Tether',?,?)",
        (now, now),
    )
    conn.execute(
        """INSERT INTO markets(id,exchange_id,base_coin_id,quote_coin_id,symbol,market_type,created_at)
           VALUES('market-1','binance','btc','usdt','BTC/USDT','spot',?)""",
        (now,),
    )


@pytest.fixture
def read_db(tmp_path):
    path = tmp_path / "b01-read.db"
    reset_and_apply(str(path))
    conn = open_connection(path)
    _seed(conn)
    yield conn
    conn.close()


def _insert_book(conn, *, integrity="SYNCED", health="CONNECTED", sequence="10"):
    conn.execute(
        """INSERT INTO orderbook_observations(
             observation_id,market_id,source_id,connection_epoch,sequence_id,
             observation_kind,source_ts,received_at,as_of,connection_health,
             integrity_status,checksum_status,origin,data_state,
             exchange_profile_version,contract_version,
             top_bid_price,top_bid_quantity,top_ask_price,top_ask_quantity)
           VALUES('obs-1','market-1','binance','epoch-1',?,'SNAPSHOT',NULL,
             '2026-12-29T00:00:01Z','2026-12-29T00:00:01Z',?,?, 'VERIFIED',
             'LIVE','PARTIAL','profile-v1','b01-v1','100','2','101','3')""",
        (sequence, health, integrity),
    )
    conn.execute(
        """INSERT INTO orderbook_stream_state(
             market_id,source_id,metric_id,connection_epoch,connection_health,
             integrity_status,last_sequence_id,last_source_ts,reason_code,updated_at)
           VALUES('market-1','binance','orderbook','epoch-1',?,?,?,NULL,NULL,
             '2026-12-29T00:00:01Z')""",
        (health, integrity, sequence),
    )
    conn.execute(
        """INSERT INTO orderbook_observation_levels(
             observation_id,side,level_index,price_decimal,quantity_decimal)
           VALUES('obs-1','BID',0,'100','2'),('obs-1','ASK',0,'101','3')"""
    )


def test_latest_orderbook_returns_levels_with_integrity_and_no_freshness_claim(read_db):
    _insert_book(read_db)
    result = B01ReadService(read_db).latest_orderbook(
        market_id="market-1", source_id="binance"
    )
    assert result["integrity_eligible"] is True
    assert result["freshness"] == "UNASSESSED"
    assert result["origin_eligible"] is True
    assert result["production_eligible"] is False
    assert [x["side"] for x in result["levels"]] == ["ASK", "BID"]
    assert result["read_contract_version"] == "b01-read-v1"


def test_latest_orderbook_hides_levels_when_stream_state_is_not_synced(read_db):
    _insert_book(read_db, integrity="GAP_DETECTED", health="DEGRADED")
    result = B01ReadService(read_db).latest_orderbook(
        market_id="market-1", source_id="binance"
    )
    assert result["integrity_eligible"] is False
    assert result["levels"] == []


def test_latest_orderbook_requires_matching_stream_epoch_and_sequence(read_db):
    _insert_book(read_db)
    read_db.execute(
        "UPDATE orderbook_stream_state SET last_sequence_id='11' WHERE market_id='market-1'"
    )
    result = B01ReadService(read_db).latest_orderbook(
        market_id="market-1", source_id="binance"
    )
    assert result["integrity_eligible"] is False
    assert result["levels"] == []


def test_derivative_reader_uses_allowlist_and_returns_raw_observation(read_db):
    read_db.execute("UPDATE markets SET market_type='swap' WHERE id='market-1'")
    service = B01ReadService(read_db)
    assert service.latest_derivative(
        metric="funding", market_id="market-1", source_id="binance"
    ) is None
    with pytest.raises(B01ReadRejected, match="unsupported_derivative_metric"):
        service.latest_derivative(
            metric="funding; DROP TABLE markets", market_id="market-1", source_id="binance"
        )


def test_derivative_reader_preserves_raw_semantics_and_marks_rest_continuity_unverified(read_db):
    read_db.execute("UPDATE markets SET market_type='swap' WHERE id='market-1'")
    read_db.execute(
        """INSERT INTO funding_observations(
             observation_id,market_id,source_id,connection_epoch,sequence_id,
             source_ts,received_at,as_of,funding_rate_decimal,funding_interval_seconds,
             next_funding_ts,funding_convention,exchange_profile_version,contract_version,
             origin,data_state,rate_kind)
           VALUES('funding-1','market-1','binance','epoch-1','funding:1',NULL,
             '2026-12-29T00:00:01Z','2026-12-29T00:00:01Z','0.001',28800,NULL,
             'SIMPLE_PER_INTERVAL','profile-v1','b01-v1','LIVE','PARTIAL','SETTLED')"""
    )
    read_db.execute(
        """INSERT INTO orderbook_stream_state(
             market_id,source_id,metric_id,connection_epoch,connection_health,
             integrity_status,last_sequence_id,last_source_ts,reason_code,updated_at)
           VALUES('market-1','binance','funding','epoch-1','CONNECTED','UNVERIFIED',
             'funding:1',NULL,'rest_poll_no_continuity_proof','2026-12-29T00:00:01Z')"""
    )
    result = B01ReadService(read_db).latest_derivative(
        metric="funding", market_id="market-1", source_id="binance"
    )
    assert result["funding_rate_decimal"] == "0.001"
    assert result["funding_interval_seconds"] == 28800
    assert result["rate_kind"] == "SETTLED"
    assert result["origin_eligible"] is True
    assert result["production_eligible"] is False
    assert result["continuity_verified"] is False
    assert result["freshness"] == "UNASSESSED"


def test_mock_orderbook_never_becomes_integrity_eligible(read_db):
    _insert_book(read_db)
    read_db.execute(
        "UPDATE orderbook_observations SET origin='MOCK' WHERE observation_id='obs-1'"
    )
    result = B01ReadService(read_db).latest_orderbook(
        market_id="market-1", source_id="binance"
    )
    assert result["integrity_eligible"] is False
    assert result["levels"] == []


def test_mock_derivative_never_claims_verified_continuity(read_db):
    read_db.execute("UPDATE markets SET market_type='swap' WHERE id='market-1'")
    read_db.execute(
        """INSERT INTO funding_observations(
             observation_id,market_id,source_id,connection_epoch,sequence_id,
             source_ts,received_at,as_of,funding_rate_decimal,funding_interval_seconds,
             next_funding_ts,funding_convention,exchange_profile_version,contract_version,
             origin,data_state,rate_kind)
           VALUES('funding-mock','market-1','binance','epoch-1','funding:mock',NULL,
             '2026-12-29T00:00:01Z','2026-12-29T00:00:01Z','0.001',28800,NULL,
             'SIMPLE_PER_INTERVAL','profile-v1','b01-v1','MOCK','MOCK','SETTLED')"""
    )
    read_db.execute(
        """INSERT INTO orderbook_stream_state(
             market_id,source_id,metric_id,connection_epoch,connection_health,
             integrity_status,last_sequence_id,last_source_ts,reason_code,updated_at)
           VALUES('market-1','binance','funding','epoch-1','CONNECTED','SYNCED',
             'funding:mock',NULL,NULL,'2026-12-29T00:00:01Z')"""
    )
    result = B01ReadService(read_db).latest_derivative(
        metric="funding", market_id="market-1", source_id="binance"
    )
    assert result["continuity_verified"] is False


def test_orderbook_reader_rejects_non_spot_market(read_db):
    _insert_book(read_db)
    read_db.execute("UPDATE markets SET market_type='swap' WHERE id='market-1'")
    with pytest.raises(B01ReadRejected, match="spot_market_required"):
        B01ReadService(read_db).latest_orderbook(
            market_id="market-1", source_id="binance"
        )


def test_derivative_reader_rejects_spot_market(read_db):
    with pytest.raises(B01ReadRejected, match="derivatives_market_required"):
        B01ReadService(read_db).latest_derivative(
            metric="funding", market_id="market-1", source_id="binance"
        )


def test_readers_reject_cross_exchange_source_identity(read_db):
    with pytest.raises(B01ReadRejected, match="market_source_exchange_mismatch"):
        B01ReadService(read_db).latest_orderbook(
            market_id="market-1", source_id="bybit"
        )
    read_db.execute("UPDATE markets SET market_type='swap' WHERE id='market-1'")
    with pytest.raises(B01ReadRejected, match="market_source_exchange_mismatch"):
        B01ReadService(read_db).latest_derivative(
            metric="funding", market_id="market-1", source_id="bybit"
        )


def test_open_interest_current_and_history_reads_remain_separate_and_match_stream_ids(read_db):
    read_db.execute("UPDATE markets SET market_type='swap' WHERE id='market-1'")
    common = (
        "market-1", "binance", "epoch-oi", None,
        "2026-12-29T00:00:01Z", "2026-12-29T00:00:01Z",
        "CONTRACTS", "profile-v1", "b01-v1", "LIVE", "PARTIAL",
    )
    for observation_id, sequence_id, value in (
        ("oi-current", "current:1700000000000", "10"),
        ("oi-history", "history:5m:1700000000000", "20"),
    ):
        read_db.execute(
            """INSERT INTO open_interest_observations(
                 observation_id,market_id,source_id,connection_epoch,sequence_id,
                 source_ts,received_at,as_of,raw_value_decimal,raw_unit,
                 exchange_profile_version,contract_version,origin,data_state)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (observation_id, "market-1", "binance", "epoch-oi", sequence_id,
             "2023-11-14T22:13:20Z", "2026-12-29T00:00:01Z", "2026-12-29T00:00:01Z",
             value, "CONTRACTS", "profile-v1", "b01-v1", "LIVE", "PARTIAL"),
        )
    read_db.execute(
        """INSERT INTO open_interest_observations(
             observation_id,market_id,source_id,connection_epoch,sequence_id,
             source_ts,received_at,as_of,raw_value_decimal,raw_unit,
             exchange_profile_version,contract_version,origin,data_state)
           VALUES('oi-history-older','market-1','binance','epoch-oi',
             'history:5m:1699999999000','2023-11-14T22:13:19Z',
             '2026-12-29T00:00:01Z','2026-12-29T00:00:01Z','19','CONTRACTS',
             'profile-v1','b01-v1','LIVE','PARTIAL')"""
    )
    for metric_id, sequence_id in (
        ("open_interest_current", "current:1700000000000"),
        ("open_interest_history", "history:5m:1700000000000"),
    ):
        read_db.execute(
            """INSERT INTO orderbook_stream_state(
                 market_id,source_id,metric_id,connection_epoch,connection_health,
                 integrity_status,last_sequence_id,last_source_ts,reason_code,updated_at)
               VALUES('market-1','binance',?,'epoch-oi','CONNECTED','SYNCED',?,
                 NULL,NULL,'2026-12-29T00:00:01Z')""",
            (metric_id, sequence_id),
        )
    service = B01ReadService(read_db)
    current = service.latest_derivative(
        metric="open_interest_current", market_id="market-1", source_id="binance"
    )
    history = service.latest_derivative(
        metric="open_interest_history", market_id="market-1", source_id="binance"
    )
    assert current["observation_id"] == "oi-current"
    assert current["raw_value_decimal"] == "10"
    assert current["continuity_verified"] is True
    assert history["observation_id"] == "oi-history"
    assert history["raw_value_decimal"] == "20"
    assert history["continuity_verified"] is True


def test_long_short_reader_uses_collector_metric_identity(read_db):
    read_db.execute("UPDATE markets SET market_type='swap' WHERE id='market-1'")
    read_db.execute(
        """INSERT INTO long_short_observations(
             observation_id,market_id,source_id,connection_epoch,sequence_id,
             source_ts,received_at,as_of,long_pct_decimal,short_pct_decimal,
             ratio_decimal,population_definition,time_window_seconds,
             exchange_profile_version,contract_version,origin,data_state)
           VALUES('ls-1','market-1','binance','epoch-ls','global_accounts:5m:1700000000000',
             NULL,'2026-12-29T00:00:01Z','2026-12-29T00:00:01Z','60','40','1.5',
             'ALL_TRADER_ACCOUNTS',300,'profile-v1','b01-v1','LIVE','PARTIAL')"""
    )
    read_db.execute(
        """INSERT INTO orderbook_stream_state(
             market_id,source_id,metric_id,connection_epoch,connection_health,
             integrity_status,last_sequence_id,last_source_ts,reason_code,updated_at)
           VALUES('market-1','binance','long_short_global_accounts','epoch-ls',
             'CONNECTED','SYNCED','global_accounts:5m:1700000000000',NULL,NULL,
             '2026-12-29T00:00:01Z')"""
    )
    result = B01ReadService(read_db).latest_derivative(
        metric="long_short", market_id="market-1", source_id="binance"
    )
    assert result["population_definition"] == "ALL_TRADER_ACCOUNTS"
    assert result["continuity_verified"] is True


def test_historical_orderbook_uses_observation_integrity_not_mutable_current_stream_state(read_db):
    _insert_book(read_db)
    read_db.execute(
        """UPDATE orderbook_stream_state
           SET connection_epoch='epoch-2',connection_health='DEGRADED',
               integrity_status='GAP_DETECTED',last_sequence_id='11',
               reason_code='later_sequence_gap'
           WHERE market_id='market-1' AND source_id='binance' AND metric_id='orderbook'"""
    )
    service = B01ReadService(read_db)
    latest = service.latest_orderbook(market_id="market-1", source_id="binance")
    historical = service.historical_orderbook(
        observation_id="obs-1", market_id="market-1", source_id="binance"
    )
    assert latest["integrity_eligible"] is False
    assert latest["levels"] == []
    assert historical["historical_integrity_status"] == "SYNCED"
    assert historical["historical_integrity_eligible"] is True
    assert historical["current_stream_state_applied"] is False
    assert historical["production_eligible"] is False
    assert historical["freshness"] == "UNASSESSED"
    assert len(historical["levels"]) == 2


def test_historical_orderbook_requires_exact_observation_identity(read_db):
    _insert_book(read_db)
    service = B01ReadService(read_db)
    assert service.historical_orderbook(
        observation_id="missing", market_id="market-1", source_id="binance"
    ) is None
    with pytest.raises(B01ReadRejected, match="market_source_exchange_mismatch"):
        service.historical_orderbook(
            observation_id="obs-1", market_id="market-1", source_id="bybit"
        )


def test_historical_derivative_does_not_infer_rest_integrity_from_current_state(read_db):
    read_db.execute("UPDATE markets SET market_type='swap' WHERE id='market-1'")
    read_db.execute(
        """INSERT INTO funding_observations(
             observation_id,market_id,source_id,connection_epoch,sequence_id,
             source_ts,received_at,as_of,funding_rate_decimal,funding_interval_seconds,
             next_funding_ts,funding_convention,exchange_profile_version,contract_version,
             origin,data_state,rate_kind)
           VALUES('funding-historical','market-1','binance','epoch-1','funding:1',NULL,
             '2026-12-29T00:00:01Z','2026-12-29T00:00:01Z','0.001',28800,NULL,
             'SIMPLE_PER_INTERVAL','profile-v1','b01-v1','LIVE','PARTIAL','SETTLED')"""
    )
    read_db.execute(
        """INSERT INTO orderbook_stream_state(
             market_id,source_id,metric_id,connection_epoch,connection_health,
             integrity_status,last_sequence_id,last_source_ts,reason_code,updated_at)
           VALUES('market-1','binance','funding','epoch-1','CONNECTED','SYNCED',
             'funding:1',NULL,NULL,'2026-12-29T00:00:01Z')"""
    )
    result = B01ReadService(read_db).historical_derivative(
        metric="funding", observation_id="funding-historical",
        market_id="market-1", source_id="binance"
    )
    assert result["funding_rate_decimal"] == "0.001"
    assert result["historical_integrity_status"] == "NOT_STORED"
    assert result["continuity_verified"] is False
    assert result["current_stream_state_applied"] is False
    assert result["production_eligible"] is False
    assert result["freshness"] == "UNASSESSED"


@pytest.mark.parametrize(
    ("integrity_status", "origin", "checksum_status"),
    [
        ("GAP_DETECTED", "LIVE", "VERIFIED"),
        ("SYNCED", "MOCK", "VERIFIED"),
        ("SYNCED", "LIVE", "MISMATCH"),
        ("SYNCED", "LIVE", "UNVERIFIED"),
    ],
)
def test_historical_orderbook_with_untrusted_observation_evidence_hides_levels(
    read_db, integrity_status, origin, checksum_status
):
    _insert_book(read_db)
    read_db.execute(
        """UPDATE orderbook_observations
           SET integrity_status=?, origin=?, checksum_status=?
           WHERE observation_id='obs-1'""",
        (integrity_status, origin, checksum_status),
    )
    result = B01ReadService(read_db).historical_orderbook(
        observation_id="obs-1", market_id="market-1", source_id="binance"
    )
    assert result["historical_integrity_status"] == integrity_status
    assert result["historical_integrity_eligible"] is False
    assert result["origin_eligible"] is (origin == "LIVE")
    assert result["levels"] == []
    assert result["freshness"] == "UNASSESSED"
    assert result["production_eligible"] is False


def test_historical_orderbook_allows_explicitly_unsupported_checksum_without_claiming_production(
    read_db,
):
    _insert_book(read_db)
    read_db.execute(
        "UPDATE orderbook_observations SET checksum_status='UNSUPPORTED' WHERE observation_id='obs-1'"
    )
    result = B01ReadService(read_db).historical_orderbook(
        observation_id="obs-1", market_id="market-1", source_id="binance"
    )
    assert result["historical_integrity_eligible"] is True
    assert len(result["levels"]) == 2
    assert result["production_eligible"] is False
    assert result["freshness"] == "UNASSESSED"


def _insert_liquidation_event(
    read_db, *, event_id="liq-1", integrity_status="SYNCED", origin="LIVE"
):
    read_db.execute("UPDATE markets SET market_type='swap' WHERE id='market-1'")
    read_db.execute(
        """INSERT INTO liquidation_events(
             event_id,market_id,source_id,connection_epoch,provider_event_id,
             dedupe_key,source_event_ts,received_at,side,amount_decimal,amount_unit,
             price_decimal,dedupe_method_version,exchange_profile_version,
             contract_version,integrity_status,origin,data_state)
           VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (event_id, "market-1", "binance", "epoch-liq", "provider-1",
         f"provider:market-1:{event_id}", "2026-12-29T00:00:00Z",
         "2026-12-29T00:00:01Z", "LONG", "2.5", "CONTRACTS", "50000",
         "provider-id-v1", "profile-v1", "b01-v1", integrity_status,
         origin, "PARTIAL"),
    )


def test_historical_liquidation_reads_exact_event_without_claiming_continuity(read_db):
    _insert_liquidation_event(read_db)
    result = B01ReadService(read_db).historical_liquidation(
        event_id="liq-1", market_id="market-1", source_id="binance"
    )
    assert result["event_id"] == "liq-1"
    assert result["provider_event_id"] == "provider-1"
    assert result["side"] == "LONG"
    assert result["amount_decimal"] == "2.5"
    assert result["amount_unit"] == "CONTRACTS"
    assert result["historical_integrity_status"] == "SYNCED"
    assert result["event_integrity_eligible"] is True
    assert result["current_stream_state_applied"] is False
    assert result["production_eligible"] is False
    assert result["freshness"] == "UNASSESSED"


def test_historical_liquidation_preserves_untrusted_event_status(read_db):
    _insert_liquidation_event(read_db, integrity_status="GAP_DETECTED")
    result = B01ReadService(read_db).historical_liquidation(
        event_id="liq-1", market_id="market-1", source_id="binance"
    )
    assert result["historical_integrity_status"] == "GAP_DETECTED"
    assert result["event_integrity_eligible"] is False
    assert result["production_eligible"] is False


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("amount_decimal", "NaN"),
        ("amount_decimal", "0"),
        ("price_decimal", "Infinity"),
    ],
)
def test_historical_liquidation_does_not_mark_malformed_raw_event_eligible(
    read_db, field, value
):
    _insert_liquidation_event(read_db)
    read_db.execute(
        f"UPDATE liquidation_events SET {field}=? WHERE event_id='liq-1'",
        (value,),
    )
    result = B01ReadService(read_db).historical_liquidation(
        event_id="liq-1", market_id="market-1", source_id="binance"
    )
    assert result["historical_integrity_status"] == "SYNCED"
    assert result["event_integrity_eligible"] is False
    assert result["production_eligible"] is False


def test_historical_liquidation_requires_exact_derivative_market_source_and_event(read_db):
    _insert_liquidation_event(read_db)
    service = B01ReadService(read_db)
    assert service.historical_liquidation(
        event_id="missing", market_id="market-1", source_id="binance"
    ) is None
    with pytest.raises(B01ReadRejected, match="market_source_exchange_mismatch"):
        service.historical_liquidation(
            event_id="liq-1", market_id="market-1", source_id="bybit"
        )
    with pytest.raises(B01ReadRejected, match="event_id_required"):
        service.historical_liquidation(
            event_id=" ", market_id="market-1", source_id="binance"
        )


def test_historical_derivative_rejects_unapproved_metric_and_cross_exchange_identity(read_db):
    read_db.execute("UPDATE markets SET market_type='swap' WHERE id='market-1'")
    service = B01ReadService(read_db)
    with pytest.raises(B01ReadRejected, match="unsupported_derivative_metric"):
        service.historical_derivative(
            metric="funding; DROP TABLE markets", observation_id="x",
            market_id="market-1", source_id="binance"
        )
    with pytest.raises(B01ReadRejected, match="market_source_exchange_mismatch"):
        service.historical_derivative(
            metric="funding", observation_id="x",
            market_id="market-1", source_id="bybit"
        )


def test_historical_orderbook_hides_levels_when_a_side_is_missing(read_db):
    _insert_book(read_db)
    read_db.execute(
        "DELETE FROM orderbook_observation_levels WHERE observation_id='obs-1' AND side='ASK'"
    )
    result = B01ReadService(read_db).historical_orderbook(
        observation_id="obs-1", market_id="market-1", source_id="binance"
    )
    assert result["observation_integrity_eligible"] is True
    assert result["levels_integrity_eligible"] is False
    assert result["historical_integrity_eligible"] is False
    assert result["levels"] == []
    assert result["freshness"] == "UNASSESSED"


def test_historical_orderbook_hides_levels_when_level_header_disagrees(read_db):
    _insert_book(read_db)
    read_db.execute(
        """UPDATE orderbook_observation_levels SET price_decimal='99'
           WHERE observation_id='obs-1' AND side='BID' AND level_index=0"""
    )
    result = B01ReadService(read_db).historical_orderbook(
        observation_id="obs-1", market_id="market-1", source_id="binance"
    )
    assert result["observation_integrity_eligible"] is True
    assert result["levels_integrity_eligible"] is False
    assert result["levels"] == []


def test_latest_orderbook_hides_levels_when_level_quantity_is_invalid(read_db):
    _insert_book(read_db)
    read_db.execute(
        """UPDATE orderbook_observation_levels SET quantity_decimal='0'
           WHERE observation_id='obs-1' AND side='ASK' AND level_index=0"""
    )
    result = B01ReadService(read_db).latest_orderbook(
        market_id="market-1", source_id="binance"
    )
    assert result["stream_integrity_eligible"] is True
    assert result["levels_integrity_eligible"] is False
    assert result["integrity_eligible"] is False
    assert result["levels"] == []


def test_historical_derivative_metric_families_keep_continuity_not_stored(read_db):
    read_db.execute("UPDATE markets SET market_type='swap' WHERE id='market-1'")
    read_db.execute(
        """INSERT INTO open_interest_observations(
             observation_id,market_id,source_id,connection_epoch,sequence_id,
             source_ts,received_at,as_of,raw_value_decimal,raw_unit,
             exchange_profile_version,contract_version,origin,data_state)
           VALUES
             ('oi-current-h','market-1','binance','epoch-oi','current:1',NULL,
              '2026-12-29T00:00:01Z','2026-12-29T00:00:01Z','12','CONTRACTS',
              'profile-v1','b01-v1','LIVE','PARTIAL'),
             ('oi-history-h','market-1','binance','epoch-oi','history:5m:1',NULL,
              '2026-12-29T00:00:01Z','2026-12-29T00:00:01Z','11','CONTRACTS',
              'profile-v1','b01-v1','LIVE','PARTIAL')"""
    )
    read_db.execute(
        """INSERT INTO long_short_observations(
             observation_id,market_id,source_id,connection_epoch,sequence_id,
             source_ts,received_at,as_of,long_pct_decimal,short_pct_decimal,
             ratio_decimal,population_definition,time_window_seconds,
             exchange_profile_version,contract_version,origin,data_state)
           VALUES('ls-h','market-1','binance','epoch-ls','global_accounts:5m:1',
             NULL,'2026-12-29T00:00:01Z','2026-12-29T00:00:01Z','55','45','1.22',
             'ALL_TRADER_ACCOUNTS',300,'profile-v1','b01-v1','LIVE','PARTIAL')"""
    )
    read_db.execute(
        """INSERT INTO leverage_observations(
             observation_id,market_id,source_id,connection_epoch,sequence_id,
             source_ts,received_at,as_of,status,value_decimal,input_source_ids_json,
             reason_code,exchange_profile_version,contract_version,origin,data_state)
           VALUES('lev-h','market-1','binance','epoch-lev','leverage:1',NULL,
             '2026-12-29T00:00:01Z','2026-12-29T00:00:01Z','UNAVAILABLE',NULL,
             '[]','not_available','profile-v1','b01-v1','LIVE','UNAVAILABLE')"""
    )
    service = B01ReadService(read_db)
    cases = (
        ("open_interest_current", "oi-current-h", "raw_value_decimal", "12"),
        ("open_interest_history", "oi-history-h", "raw_value_decimal", "11"),
        ("long_short", "ls-h", "population_definition", "ALL_TRADER_ACCOUNTS"),
        ("leverage", "lev-h", "status", "UNAVAILABLE"),
    )
    for metric, observation_id, field, expected in cases:
        result = service.historical_derivative(
            metric=metric, observation_id=observation_id,
            market_id="market-1", source_id="binance"
        )
        assert result[field] == expected
        assert result["historical_integrity_status"] == "NOT_STORED"
        assert result["continuity_verified"] is False
        assert result["current_stream_state_applied"] is False
        assert result["production_eligible"] is False
        assert result["freshness"] == "UNASSESSED"


def test_historical_orderbook_accepts_valid_multi_level_side_order(read_db):
    _insert_book(read_db)
    read_db.execute(
        """INSERT INTO orderbook_observation_levels(
             observation_id,side,level_index,price_decimal,quantity_decimal)
           VALUES('obs-1','BID',1,'99','4'),('obs-1','ASK',1,'102','5')"""
    )
    result = B01ReadService(read_db).historical_orderbook(
        observation_id="obs-1", market_id="market-1", source_id="binance"
    )
    assert result["historical_integrity_eligible"] is True
    assert result["levels_integrity_eligible"] is True
    assert len(result["levels"]) == 4


@pytest.mark.parametrize(
    "mutation",
    ["invalid_decimal", "index_gap", "crossed_header", "wrong_side_order"],
)
def test_historical_orderbook_fails_closed_on_malformed_multi_level_depth(read_db, mutation):
    _insert_book(read_db)
    read_db.execute(
        """INSERT INTO orderbook_observation_levels(
             observation_id,side,level_index,price_decimal,quantity_decimal)
           VALUES('obs-1','BID',1,'99','4'),('obs-1','ASK',1,'102','5')"""
    )
    if mutation == "invalid_decimal":
        read_db.execute(
            """UPDATE orderbook_observation_levels SET price_decimal='NaN'
               WHERE observation_id='obs-1' AND side='BID' AND level_index=1"""
        )
    elif mutation == "index_gap":
        read_db.execute(
            """UPDATE orderbook_observation_levels SET level_index=2
               WHERE observation_id='obs-1' AND side='BID' AND level_index=1"""
        )
    elif mutation == "crossed_header":
        read_db.execute(
            """UPDATE orderbook_observations SET top_ask_price='99'
               WHERE observation_id='obs-1'"""
        )
        read_db.execute(
            """UPDATE orderbook_observation_levels SET price_decimal='99'
               WHERE observation_id='obs-1' AND side='ASK' AND level_index=0"""
        )
    elif mutation == "wrong_side_order":
        read_db.execute(
            """UPDATE orderbook_observation_levels SET price_decimal='100.5'
               WHERE observation_id='obs-1' AND side='ASK' AND level_index=1"""
        )
    result = B01ReadService(read_db).historical_orderbook(
        observation_id="obs-1", market_id="market-1", source_id="binance"
    )
    assert result["observation_integrity_eligible"] is True
    assert result["levels_integrity_eligible"] is False
    assert result["historical_integrity_eligible"] is False
    assert result["levels"] == []
    assert result["production_eligible"] is False


def test_historical_open_interest_rejects_current_history_metric_cross_read(read_db):
    read_db.execute("UPDATE markets SET market_type='swap' WHERE id='market-1'")
    read_db.execute(
        """INSERT INTO open_interest_observations(
             observation_id,market_id,source_id,connection_epoch,sequence_id,
             source_ts,received_at,as_of,raw_value_decimal,raw_unit,
             exchange_profile_version,contract_version,origin,data_state)
           VALUES
             ('oi-current-x','market-1','binance','epoch-x','current:123',NULL,
              '2026-12-29T00:00:01Z','2026-12-29T00:00:01Z','10','CONTRACTS',
              'profile-v1','b01-v1','LIVE','PARTIAL'),
             ('oi-history-x','market-1','binance','epoch-x','history:5m:123',NULL,
              '2026-12-29T00:00:01Z','2026-12-29T00:00:01Z','9','CONTRACTS',
              'profile-v1','b01-v1','LIVE','PARTIAL')"""
    )
    service = B01ReadService(read_db)
    with pytest.raises(B01ReadRejected, match="historical_derivative_metric_identity_mismatch"):
        service.historical_derivative(
            metric="open_interest_current", observation_id="oi-history-x",
            market_id="market-1", source_id="binance"
        )
    with pytest.raises(B01ReadRejected, match="historical_derivative_metric_identity_mismatch"):
        service.historical_derivative(
            metric="open_interest_history", observation_id="oi-current-x",
            market_id="market-1", source_id="binance"
        )
    assert service.historical_derivative(
        metric="open_interest_current", observation_id="oi-current-x",
        market_id="market-1", source_id="binance"
    )["raw_value_decimal"] == "10"
    assert service.historical_derivative(
        metric="open_interest_history", observation_id="oi-history-x",
        market_id="market-1", source_id="binance"
    )["raw_value_decimal"] == "9"
