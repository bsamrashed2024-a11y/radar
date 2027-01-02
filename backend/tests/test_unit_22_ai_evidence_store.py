from datetime import datetime, timedelta, timezone
from decimal import Decimal
import sqlite3

import pytest

from radar.ai.context import RadarAIContextError, ReadOnlyToolRegistry, ReadToolRequest
from radar.ai.evidence_store import (
    AIEvidenceReadService,
    AIEvidenceStoreError,
    list_indicator_snapshots,
    list_school_findings,
    persist_indicator_point,
    persist_school_finding,
)
from radar.ai.handlers import (
    register_indicator_snapshot_handler,
    register_school_findings_handler,
)
from radar.analytics.indicators import calculate_indicator
from radar.analytics.school_signals import evaluate_indicator_school
from radar.analytics.timeframes import Candle
from radar.db.migrations import apply_migrations

UTC = timezone.utc
BASE = datetime(2027, 1, 1, tzinfo=UTC)


def candle_series(count=60):
    rows = []
    for i in range(count):
        start = BASE + timedelta(minutes=5 * i)
        close = Decimal("100") + Decimal(i) / Decimal(5) + Decimal(i % 4) * Decimal("0.7")
        open_price = close - Decimal("0.3")
        rows.append(Candle(
            candle_id=f"c{i}", market_id="BTC-USDT", source_id="fixture-source",
            market_type="SPOT", contract_id=None, quote_currency="USDT",
            timeframe="5m", start=start, end=start + timedelta(minutes=5),
            open=open_price, high=max(open_price, close) + Decimal("1.1"),
            low=min(open_price, close) - Decimal("0.9"), close=close,
            volume=Decimal(i + 1), volume_unit="BTC", volume_semantics="BASE_ASSET",
            state="CLOSED", kind="NATIVE", origin="TEST_FIXTURE",
            data_state="TEST_FIXTURE", capability_status="UNTESTED",
            source_ts=start + timedelta(minutes=4), received_at=start + timedelta(minutes=4),
            evaluated_at=start + timedelta(minutes=5),
        ))
    return rows


def database():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    apply_migrations(conn)
    return conn


def test_indicator_snapshot_round_trip_is_append_only_and_idempotent():
    conn = database()
    candles = candle_series()
    point = calculate_indicator("sma", candles, {"period": 5})[-1]
    snapshot_id = persist_indicator_point(conn, point)
    assert persist_indicator_point(conn, point) == snapshot_id

    records = list_indicator_snapshots(
        conn, market_id="BTC-USDT", source_id="fixture-source", timeframe="5m",
        as_of=point.evaluated_at, indicator_id="sma",
    )
    assert len(records) == 1
    record = records[0]
    assert record["snapshot_id"] == snapshot_id
    assert record["formula_id"] == point.formula_id
    assert record["formula_version"] == point.formula_version
    assert record["values"] == {"value": str(point.values["value"])}
    assert len(record["input_provenance"]) == point.input_count
    assert record["origin"] == "TEST_FIXTURE"
    assert record["data_state"] == "TEST_FIXTURE"

    with pytest.raises(sqlite3.IntegrityError, match="append_only"):
        conn.execute(
            "UPDATE unit10_indicator_snapshots SET status='LIVE' WHERE snapshot_id=?",
            (snapshot_id,),
        )
    with pytest.raises(sqlite3.IntegrityError, match="append_only"):
        conn.execute(
            "DELETE FROM unit10_indicator_snapshots WHERE snapshot_id=?",
            (snapshot_id,),
        )
    conn.close()


def test_school_finding_requires_matching_persisted_evidence_and_round_trips():
    conn = database()
    candles = candle_series()
    candle = candles[-1]
    point = calculate_indicator("rsi", candles)[-1]
    snapshot_id = persist_indicator_point(conn, point)
    signal = evaluate_indicator_school("momentum.rsi_regime", [point], candle)
    finding_id = persist_school_finding(
        conn, signal, candle, evidence_snapshot_ids=[snapshot_id]
    )
    records = list_school_findings(
        conn, market_id="BTC-USDT", source_id="fixture-source", timeframe="5m",
        as_of=candle.evaluated_at, school_id="momentum.rsi_regime",
    )
    assert len(records) == 1
    assert records[0]["finding_id"] == finding_id
    assert records[0]["evidence_snapshot_ids"] == [snapshot_id]
    assert records[0]["production_eligible"] == 0
    assert records[0]["freshness"] == "UNASSESSED"
    with pytest.raises(sqlite3.IntegrityError, match="append_only"):
        conn.execute(
            "UPDATE unit11_school_findings SET finding='LIVE' WHERE finding_id=?",
            (finding_id,),
        )
    with pytest.raises(sqlite3.IntegrityError, match="append_only"):
        conn.execute(
            "DELETE FROM unit11_school_findings WHERE finding_id=?",
            (finding_id,),
        )
    conn.close()


def test_school_finding_rejects_missing_or_cross_candle_evidence():
    conn = database()
    candles = candle_series()
    point = calculate_indicator("rsi", candles)[-1]
    signal = evaluate_indicator_school("momentum.rsi_regime", [point], candles[-1])
    with pytest.raises(AIEvidenceStoreError, match="school_evidence_snapshot_missing"):
        persist_school_finding(conn, signal, candles[-1], evidence_snapshot_ids=["missing"])

    other_candles = candle_series()
    other_candles[-1] = Candle(
        **{**other_candles[-1].__dict__, "candle_id": "other"}
    )
    # Dataclass slots have no __dict__; construct a mismatch by replacing identity.
    from dataclasses import replace
    other = replace(candles[-1], candle_id="other")
    snapshot_id = persist_indicator_point(conn, point)
    with pytest.raises(AIEvidenceStoreError, match="school_evidence_identity_mismatch"):
        persist_school_finding(conn, signal, other, evidence_snapshot_ids=[snapshot_id])
    conn.close()


def test_ai_indicator_and_school_handlers_are_read_only_and_bounded():
    conn = database()
    candles = candle_series()
    candle = candles[-1]
    point = calculate_indicator("rsi", candles)[-1]
    snapshot_id = persist_indicator_point(conn, point)
    signal = evaluate_indicator_school("momentum.rsi_regime", [point], candle)
    persist_school_finding(conn, signal, candle, evidence_snapshot_ids=[snapshot_id])

    registry = ReadOnlyToolRegistry()
    service = AIEvidenceReadService(conn)
    register_indicator_snapshot_handler(registry, service)
    register_school_findings_handler(registry, service)
    as_of = candle.evaluated_at.isoformat()
    args = {
        "market_id": "BTC-USDT", "source_id": "fixture-source",
        "timeframe": "5m", "as_of": as_of,
    }
    indicators = registry.invoke(ReadToolRequest("indicator.snapshot.read", args))
    schools = registry.invoke(ReadToolRequest("school.findings.read", args))
    assert indicators["status"] == "AVAILABLE"
    assert indicators["records"][0]["data_state"] == "TEST_FIXTURE"
    assert indicators["freshness"] == "AS_OF_QUERY_ONLY"
    assert indicators["production_eligible"] is False
    assert schools["status"] == "AVAILABLE"
    assert schools["records"][0]["evidence_snapshot_ids"] == [snapshot_id]
    assert schools["production_eligible"] is False

    with pytest.raises(RadarAIContextError, match="indicator_snapshot_arguments_invalid"):
        registry.invoke(ReadToolRequest(
            "indicator.snapshot.read", {**args, "sql": "DELETE FROM unit10_indicator_snapshots"}
        ))
    with pytest.raises(RadarAIContextError, match="school_findings_as_of_must_be_timezone_aware"):
        registry.invoke(ReadToolRequest(
            "school.findings.read", {**args, "as_of": "2027-01-01T00:00:00"}
        ))
    conn.close()


def test_indicator_snapshot_reader_honors_as_of_and_limit_bounds():
    conn = database()
    candles = candle_series()
    point = calculate_indicator("sma", candles, {"period": 5})[-1]
    persist_indicator_point(conn, point)
    before = point.evaluated_at - timedelta(seconds=1)
    assert list_indicator_snapshots(
        conn, market_id="BTC-USDT", source_id="fixture-source", timeframe="5m",
        as_of=before,
    ) == []
    with pytest.raises(AIEvidenceStoreError, match="limit_out_of_bounds"):
        list_indicator_snapshots(
            conn, market_id="BTC-USDT", source_id="fixture-source", timeframe="5m",
            as_of=point.evaluated_at, limit=51,
        )
    conn.close()
