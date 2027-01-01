from datetime import datetime, timedelta, timezone

import pytest

from radar.backtesting.splits import (
    BacktestSplitError, TemporalRecord, WalkForwardWindow, split_walk_forward,
)

UTC = timezone.utc
BASE = datetime(2026, 1, 1, tzinfo=UTC)
WINDOW = WalkForwardWindow(
    "wf-1",
    BASE, BASE+timedelta(days=10),
    BASE+timedelta(days=11), BASE+timedelta(days=15),
    BASE+timedelta(days=16), BASE+timedelta(days=20),
    86400,
)


def rec(record_id, observed_day, available_day=None):
    observed = BASE+timedelta(days=observed_day)
    available = BASE+timedelta(days=available_day if available_day is not None else observed_day)
    return TemporalRecord(record_id, "BTC-USDT", observed, available, (f"ev:{record_id}",), (f"src:{record_id}",))


def test_walk_forward_splits_chronologically_and_keeps_availability_lineage():
    result = split_walk_forward(
        [rec("train", 2), rec("validation", 12), rec("test", 18), rec("late", 4, 12)],
        WINDOW,
    )
    assert result.partitions[0].record_ids == ("train",)
    assert result.partitions[1].record_ids == ("validation",)
    assert result.partitions[2].record_ids == ("test",)
    assert result.excluded_record_ids == ("late",)
    assert result.exclusion_reasons == (("late", "not_available_by_partition_end"),)
    assert "availability_time_no_lookahead" in result.limitations


def test_walk_forward_rejects_bad_boundaries_and_missing_embargo():
    bad = WalkForwardWindow(
        "bad", BASE, BASE+timedelta(days=10),
        BASE+timedelta(days=10), BASE+timedelta(days=15),
        BASE+timedelta(days=16), BASE+timedelta(days=20), 86400,
    )
    with pytest.raises(BacktestSplitError, match="chronological"):
        split_walk_forward([], bad)
    no_embargo = WalkForwardWindow(
        "bad-embargo", BASE, BASE+timedelta(days=10),
        BASE+timedelta(days=10, hours=1), BASE+timedelta(days=15),
        BASE+timedelta(days=16), BASE+timedelta(days=20), 86400,
    )
    with pytest.raises(BacktestSplitError, match="embargo"):
        split_walk_forward([], no_embargo)


def test_walk_forward_rejects_future_availability_and_duplicate_evidence():
    bad = TemporalRecord("bad", "BTC-USDT", BASE+timedelta(days=2), BASE+timedelta(days=1), ("ev:bad",), ("src:bad",))
    with pytest.raises(BacktestSplitError, match="available_before"):
        split_walk_forward([bad], WINDOW)
    with pytest.raises(BacktestSplitError, match="reused"):
        split_walk_forward([rec("a", 2), TemporalRecord("b", "BTC-USDT", BASE+timedelta(days=3), BASE+timedelta(days=3), ("ev:a",), ("src:b",))], WINDOW)


def test_walk_forward_rejects_duplicate_records_and_timezone_naive():
    with pytest.raises(BacktestSplitError, match="duplicate"):
        split_walk_forward([rec("same", 2), rec("same", 3)], WINDOW)
    naive = TemporalRecord("naive", "BTC-USDT", datetime(2026, 1, 2), datetime(2026, 1, 2), ("ev",), ("src",))
    with pytest.raises(BacktestSplitError, match="timezone"):
        split_walk_forward([naive], WINDOW)
