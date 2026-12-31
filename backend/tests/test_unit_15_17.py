"""B03 deterministic domain and persistence contract tests; no network calls."""
import sqlite3
from datetime import datetime, timezone

import pytest

from radar.db.migrations import apply_migrations
from radar.intelligence.news import (canonicalize_url, normalize_news_item, register_news_source, persist_news_item, parse_feed_payload, parse_gdelt_payload, RSSFeedClient, FeedFetchError, review_news_source_access, ingest_approved_rss_sources)
from radar.intelligence.macro import (select_macro_vintages_as_of, validate_series_definition, validate_macro_observation, fetch_macro_vintages_as_of, normalize_release_event, persist_macro_release, register_macro_series, review_macro_series_access, list_approved_macro_series)
from radar.intelligence.events import (
    derive_evidence_state, validate_event_record, validate_event_transition, persist_event_record, record_event_news_link, latest_event_news_links, sanitize_event_public_context,
)


def test_news_url_canonicalization_removes_fragment_and_normalizes_host():
    assert canonicalize_url("HTTPS://Example.COM:443/a#section") == "https://example.com/a"


def test_news_rejects_non_http_and_credentials():
    with pytest.raises(ValueError, match="news_url_invalid"):
        canonicalize_url("file:///etc/passwd")
    with pytest.raises(ValueError, match="news_url_credentials_forbidden"):
        canonicalize_url("https://user:pass@example.com/a")
    with pytest.raises(ValueError, match="news_url_host_forbidden"):
        canonicalize_url("http://127.0.0.1/feed")
    with pytest.raises(ValueError, match="news_url_host_forbidden"):
        canonicalize_url("http://localhost/feed")


def test_news_requires_aware_received_timestamp_and_preserves_missing_publication():
    item = normalize_news_item(source_id="publisher-a", title="Market update",
        url="https://example.com/story", received_at="2026-12-30T12:00:00Z")
    assert item["published_at"] is None
    assert item["verification_state"] == "UNASSESSED"
    assert item["origin"] == "ADAPTER_REQUIRED"
    with pytest.raises(ValueError, match="received_at_naive_timestamp"):
        normalize_news_item(source_id="publisher-a", title="x", url="https://example.com/x",
                            received_at="2026-12-30T12:00:00")


def test_news_identity_is_idempotent_and_source_scoped():
    args = dict(title="Headline", url="https://example.com/a", received_at="2026-12-30T12:00:00Z")
    first = normalize_news_item(source_id="a", **args)
    repeat = normalize_news_item(source_id="a", **args)
    other = normalize_news_item(source_id="b", **args)
    assert first["item_id"] == repeat["item_id"]
    assert first["item_id"] != other["item_id"]
    assert first["duplicate_key"] == other["duplicate_key"]


def test_news_future_publication_is_flagged_not_rewritten():
    item = normalize_news_item(source_id="a", title="Future-dated", url="https://example.com/a",
        received_at="2026-12-30T12:00:00Z", published_at="2026-12-31T12:00:00Z")
    assert item["published_at"] == "2026-12-31T12:00:00Z"
    assert item["timestamp_warning"] == "PUBLISHED_AFTER_RECEIPT"


def macro_row(vintage_start, vintage_end, value, source_ts, received_at):
    return {"observation_date":"2026-01-01", "realtime_start":vintage_start,
            "realtime_end":vintage_end, "value":value, "source_ts":source_ts,
            "received_at":received_at}


def test_macro_as_of_selects_only_vintage_available_at_cutoff():
    rows = [
        macro_row("2026-02-01", "2026-02-28", 100, "2026-02-01T13:00:00Z", "2026-02-01T13:01:00Z"),
        macro_row("2026-03-01", "9999-12-31", 101, "2026-03-01T13:00:00Z", "2026-03-01T13:01:00Z"),
    ]
    early = select_macro_vintages_as_of(rows, as_of="2026-02-15T00:00:00Z")
    late = select_macro_vintages_as_of(rows, as_of="2026-03-15T00:00:00Z")
    assert early[0]["value"] == 100
    assert late[0]["value"] == 101
    assert early[0]["as_of_state"] == "VINTAGE_VERIFIED_AS_OF"


def test_macro_as_of_rejects_future_received_source_and_period_rows():
    rows = [
        macro_row("2026-02-01", "9999-12-31", 100, "2026-02-20T00:00:00Z", "2026-02-20T00:00:00Z"),
        {**macro_row("2026-02-01", "9999-12-31", 101, "2026-02-10T00:00:00Z", "2026-02-20T00:00:00Z"), "observation_date":"2026-04-01"},
    ]
    assert select_macro_vintages_as_of(rows, as_of="2026-02-15T00:00:00Z") == []


def test_macro_non_vintage_rows_are_never_claimed_revision_verified():
    row = macro_row("0001-01-01", None, 3.5, "2026-02-01T00:00:00Z", "2026-02-01T00:01:00Z")
    selected = select_macro_vintages_as_of([row], as_of="2026-02-15T00:00:00Z")
    assert selected[0]["as_of_state"] == "UNVERIFIED_NO_VINTAGE"


def test_events_require_separate_factual_and_hypothesis_payloads():
    record = validate_event_record(event_id="e1", event_type="regulatory",
        factual_description="Agency published a decision.",
        first_seen_at="2026-12-30T12:00:00Z", received_at="2026-12-30T12:01:00Z",
        evidence=[{"source_id":"agency","source_family":"official","is_primary_source":True}],
        impact_hypotheses=[{"hypothesis":"May affect exchange access", "rationale":"Decision scope includes trading venues."}])
    assert record["evidence_state"] == "OFFICIAL_CONFIRMED"
    with pytest.raises(ValueError, match="event_numeric_impact_not_calibrated"):
        validate_event_record(event_id="e2", event_type="macro", factual_description="x",
            first_seen_at="2026-12-30T12:00:00Z", received_at="2026-12-30T12:01:00Z",
            evidence=[], impact_hypotheses=[{"hypothesis":"x", "rationale":"y", "probability":0.8}])


def test_event_corroboration_counts_independent_source_families_not_articles():
    same_family = [
        {"source_id":"a1", "source_family":"wire-service"},
        {"source_id":"a2", "source_family":"wire-service"},
    ]
    independent = same_family + [{"source_id":"b1", "source_family":"official-regulator"}]
    assert derive_evidence_state(same_family) == "REPORTED"
    assert derive_evidence_state(independent) == "CORROBORATED"


def test_event_state_transitions_are_fail_closed():
    assert validate_event_transition("REPORTED", "CORROBORATED") == "CORROBORATED"
    with pytest.raises(ValueError, match="event_state_transition_forbidden"):
        validate_event_transition("RETRACTED", "OFFICIAL_CONFIRMED")


def test_b03_migration_is_additive_and_idempotent():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    applied = apply_migrations(conn)
    assert 9 in applied
    assert apply_migrations(conn) == []
    names = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"news_sources", "news_intelligence_items", "event_intelligence"} <= names
    conn.close()


def test_news_persistence_is_idempotent_and_preserves_corrections():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    register_news_source(conn, source_id="publisher-a", display_name="Publisher A",
        source_type="RSS", base_url="https://example.com/feed",
        created_at="2026-12-30T12:00:00Z", enabled=True, source_family="publisher-a")
    args = dict(source_id="publisher-a", title="Headline", url="https://example.com/story",
        received_at="2026-12-30T12:01:00Z", published_at="2026-12-30T11:00:00Z")
    item = normalize_news_item(**args)
    assert persist_news_item(conn, item) == "INSERTED"
    assert persist_news_item(conn, item) == "UNCHANGED"
    corrected = normalize_news_item(**{**args, "summary":"Corrected summary"})
    assert corrected["item_id"] == item["item_id"]
    assert persist_news_item(conn, corrected) == "REVISED"
    assert conn.execute("SELECT COUNT(*) FROM news_item_revisions").fetchone()[0] == 2
    conn.close()


def test_event_persistence_appends_revision_and_rejects_regression():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    register_news_source(conn, source_id="wire-1", display_name="Wire", source_type="OTHER", base_url="https://wire.example", created_at="2026-12-30T12:00:00Z", source_family="wire")
    register_news_source(conn, source_id="agency-1", display_name="Agency", source_type="OFFICIAL", base_url="https://agency.example", created_at="2026-12-30T12:00:00Z", source_family="official-regulator")
    register_news_source(conn, source_id="primary", display_name="Primary", source_type="OFFICIAL", base_url="https://primary.example", created_at="2026-12-30T12:00:00Z", source_family="primary-agency", source_tier="PRIMARY")
    base = validate_event_record(event_id="evt-1", event_type="regulatory",
        factual_description="A regulator issued a public statement.",
        first_seen_at="2026-12-30T12:00:00Z", received_at="2026-12-30T12:01:00Z",
        evidence=[{"source_id":"wire-1", "source_family":"wire"}])
    assert persist_event_record(conn, base, category="regulatory", recorded_at="2026-12-30T12:02:00Z") == "INSERTED"
    updated = validate_event_record(event_id="evt-1", event_type="regulatory",
        factual_description="A regulator issued a public statement.",
        first_seen_at="2026-12-30T12:00:00Z", received_at="2026-12-30T12:03:00Z",
        evidence=[{"source_id":"wire-1", "source_family":"wire"},
                  {"source_id":"agency-1", "source_family":"official"}])
    assert updated["evidence_state"] == "CORROBORATED"
    assert persist_event_record(conn, updated, category="regulatory", recorded_at="2026-12-30T12:04:00Z") == "REVISED"
    row = conn.execute("SELECT revision,evidence_state FROM event_intelligence WHERE event_id='evt-1'").fetchone()
    assert (row["revision"], row["evidence_state"]) == (2, "CORROBORATED")
    assert conn.execute("SELECT COUNT(*) FROM event_intelligence_revisions").fetchone()[0] == 2
    updated["evidence_state"] = "RETRACTED"
    updated["state_reason"] = "Original publisher retracted the report."
    assert persist_event_record(conn, updated, category="regulatory", recorded_at="2026-12-30T12:05:00Z") == "REVISED"
    with pytest.raises(ValueError, match="event_state_transition_forbidden"):
        invalid = dict(updated, evidence_state="OFFICIAL_CONFIRMED", evidence=updated["evidence"] + [{"source_id":"primary","source_family":"official","is_primary_source":True}], state_reason=None)
        persist_event_record(conn, invalid, category="regulatory", recorded_at="2026-12-30T12:06:00Z")
    conn.close()


def test_rss_feed_parser_extracts_entry_without_claiming_truth():
    payload = """<?xml version="1.0"?>
    <rss version="2.0"><channel><item><guid>story-1</guid>
    <title>Example headline</title><link>https://example.com/a</link>
    <pubDate>Wed, 30 Dec 2026 11:00:00 GMT</pubDate>
    <description>Short summary</description></item></channel></rss>"""
    items = parse_feed_payload(payload, source_id="publisher",
        received_at="2026-12-30T12:00:00Z")
    assert len(items) == 1
    assert items[0]["source_native_id"] == "story-1"
    assert items[0]["published_at"] == "2026-12-30T11:00:00Z"
    assert items[0]["verification_state"] == "UNASSESSED"


def test_atom_feed_parser_handles_namespaces_and_href():
    payload = """<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="en">
      <entry><id>tag:example.com,2026:1</id><title>Atom story</title>
      <link href="https://example.com/atom"/><updated>2026-12-30T11:30:00Z</updated>
      <summary>Summary</summary></entry></feed>"""
    items = parse_feed_payload(payload, source_id="atom",
        received_at="2026-12-30T12:00:00Z")
    assert items[0]["title"] == "Atom story"
    assert items[0]["language"] == "en"


def test_feed_parser_rejects_dtd_entities_and_oversized_payload():
    with pytest.raises(ValueError, match="news_feed_dtd_forbidden"):
        parse_feed_payload("<!DOCTYPE x [<!ENTITY y 'z'>]><rss/>", source_id="x",
                           received_at="2026-12-30T12:00:00Z")
    with pytest.raises(ValueError, match="news_feed_payload_size_invalid"):
        parse_feed_payload(b"x" * (2 * 1024 * 1024 + 1), source_id="x",
                           received_at="2026-12-30T12:00:00Z")


def test_gdelt_parser_preserves_source_timestamp_and_neutral_evidence_state():
    items = parse_gdelt_payload({"articles":[{"url":"https://news.example/a",
        "title":"Reported development", "seendate":"20261230T110000Z",
        "domain":"news.example", "language":"English"}]},
        source_id="gdelt", received_at="2026-12-30T12:00:00Z")
    assert len(items) == 1
    assert items[0]["published_at"] == "2026-12-30T11:00:00Z"
    assert items[0]["verification_state"] == "UNASSESSED"


def test_macro_series_registry_requires_explicit_units_frequency_and_geography():
    valid = validate_series_definition(series_id="CPI", provider="official",
        unit="index points", frequency="MONTHLY", geography="US",
        seasonal_adjustment="SA", source_url="https://agency.example/data")
    assert valid["frequency"] == "MONTHLY"
    with pytest.raises(ValueError, match="macro_series_frequency_unverified"):
        validate_series_definition(series_id="x", provider="p", unit="units",
            frequency="UNKNOWN", geography="US", seasonal_adjustment="SA",
            source_url="https://agency.example/data")


def test_macro_release_calendar_normalizes_timezone_and_requires_actual_release():
    event = normalize_release_event(release_id="r1", series_id="CPI", provider="agency",
        scheduled_at="2026-12-30T08:30:00-05:00", source_timezone="America/New_York",
        received_at="2026-12-30T14:00:00Z")
    assert event["scheduled_at_utc"] == "2026-12-30T13:30:00Z"
    with pytest.raises(ValueError, match="macro_release_actual_time_required"):
        normalize_release_event(release_id="r2", series_id="CPI", provider="agency",
            scheduled_at="2026-12-30T13:30:00Z", source_timezone="UTC",
            received_at="2026-12-30T14:00:00Z", state="RELEASED")


def test_macro_release_persistence_tracks_reschedule_and_release_revisions():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    planned = normalize_release_event(release_id="r1", series_id="CPI", provider="agency",
        scheduled_at="2026-12-30T13:30:00Z", source_timezone="UTC",
        received_at="2026-12-30T12:00:00Z")
    assert persist_macro_release(conn, planned) == "INSERTED"
    delayed = normalize_release_event(release_id="r1", series_id="CPI", provider="agency",
        scheduled_at="2026-12-30T14:00:00Z", source_timezone="UTC",
        received_at="2026-12-30T12:30:00Z", state="DELAYED")
    assert persist_macro_release(conn, delayed) == "REVISED"
    released = normalize_release_event(release_id="r1", series_id="CPI", provider="agency",
        scheduled_at="2026-12-30T14:00:00Z", source_timezone="UTC",
        received_at="2026-12-30T14:01:00Z", state="RELEASED",
        actual_release_at="2026-12-30T14:00:00Z")
    assert persist_macro_release(conn, released) == "REVISED"
    assert conn.execute("SELECT COUNT(*) FROM macro_release_revisions").fetchone()[0] == 3
    conn.close()


def test_rss_fetch_client_uses_mock_transport_and_returns_metadata():
    import httpx
    payload = b"<rss><channel><item><title>Story</title><link>https://example.com/a</link></item></channel></rss>"
    client = httpx.Client(transport=httpx.MockTransport(lambda request:
        httpx.Response(200, headers={"content-type":"application/rss+xml"}, content=payload)))
    fetcher = RSSFeedClient(client=client)
    items, metadata = fetcher.fetch_items("https://example.com/feed", source_id="rss-a",
        received_at="2026-12-30T12:00:00Z")
    assert len(items) == 1
    assert metadata["http_status"] == 200
    assert items[0]["origin"] == "ADAPTER_REQUIRED"
    client.close()


@pytest.mark.parametrize(("status","reason"), [(429,"rate_limited"),(403,"access_denied"),(451,"geo_blocked"),(302,"redirect_requires_source_review")])
def test_rss_fetch_client_classifies_http_restrictions(status, reason):
    import httpx
    client = httpx.Client(transport=httpx.MockTransport(lambda request:
        httpx.Response(status, headers={"location":"https://other.example/feed"})))
    fetcher = RSSFeedClient(client=client)
    with pytest.raises(FeedFetchError, match=reason):
        fetcher.fetch("https://example.com/feed")
    client.close()


def test_rss_fetch_client_rejects_unverified_content_type_and_oversize():
    import httpx
    wrong = httpx.Client(transport=httpx.MockTransport(lambda request:
        httpx.Response(200, headers={"content-type":"text/html"}, content=b"<html/>")))
    with pytest.raises(FeedFetchError, match="feed_content_type_unverified"):
        RSSFeedClient(client=wrong).fetch("https://example.com/feed")
    wrong.close()
    large = httpx.Client(transport=httpx.MockTransport(lambda request:
        httpx.Response(200, headers={"content-type":"application/rss+xml"}, content=b"x"*100)))
    with pytest.raises(FeedFetchError, match="feed_payload_too_large"):
        RSSFeedClient(client=large, max_bytes=10).fetch("https://example.com/feed")
    large.close()


def test_rss_registered_fetch_rejects_unregistered_and_disabled_sources():
    import httpx
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    client = httpx.Client(transport=httpx.MockTransport(lambda request:
        httpx.Response(200, headers={"content-type":"application/rss+xml"},
            content=b"<rss><channel/></rss>")))
    fetcher = RSSFeedClient(client=client)
    with pytest.raises(FeedFetchError, match="news_source_not_registered"):
        fetcher.fetch_registered_items(conn, source_id="missing", received_at="2026-12-30T12:00:00Z")
    register_news_source(conn, source_id="off", display_name="Disabled", source_type="RSS",
        base_url="https://example.com/feed", created_at="2026-12-30T12:00:00Z", enabled=False)
    with pytest.raises(FeedFetchError, match="news_source_disabled"):
        fetcher.fetch_registered_items(conn, source_id="off", received_at="2026-12-30T12:00:00Z")
    client.close()
    conn.close()


def test_event_persistence_rejects_state_not_supported_by_evidence():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    register_news_source(conn, source_id="wire", display_name="Wire", source_type="OTHER", base_url="https://wire.example", created_at="2026-12-30T12:00:00Z", source_family="wire")
    record = validate_event_record(event_id="evt-x", event_type="regulatory",
        factual_description="A statement was reported.",
        first_seen_at="2026-12-30T12:00:00Z", received_at="2026-12-30T12:01:00Z",
        evidence=[{"source_id":"wire","source_family":"wire"}])
    record["evidence_state"] = "OFFICIAL_CONFIRMED"
    with pytest.raises(ValueError, match="event_evidence_state_mismatch"):
        persist_event_record(conn, record, category="regulatory", recorded_at="2026-12-30T12:02:00Z")
    conn.close()


def test_macro_release_duplicate_delivery_does_not_create_revision():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    record = normalize_release_event(release_id="dup", series_id="CPI", provider="agency",
        scheduled_at="2026-12-30T13:30:00Z", source_timezone="UTC",
        received_at="2026-12-30T12:00:00Z")
    assert persist_macro_release(conn, record) == "INSERTED"
    assert persist_macro_release(conn, record) == "UNCHANGED"
    assert conn.execute("SELECT COUNT(*) FROM macro_release_revisions").fetchone()[0] == 1
    conn.close()


def test_event_duplicate_delivery_does_not_create_revision():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    register_news_source(conn, source_id="wire", display_name="Wire", source_type="OTHER", base_url="https://wire.example", created_at="2026-12-30T12:00:00Z", source_family="wire")
    record = validate_event_record(event_id="evt-dup", event_type="policy",
        factual_description="Public policy notice.",
        first_seen_at="2026-12-30T12:00:00Z", received_at="2026-12-30T12:01:00Z",
        evidence=[{"source_id":"wire","source_family":"wire"}])
    assert persist_event_record(conn, record, category="policy", recorded_at="2026-12-30T12:02:00Z") == "INSERTED"
    assert persist_event_record(conn, record, category="policy", recorded_at="2026-12-30T12:03:00Z") == "UNCHANGED"
    assert conn.execute("SELECT COUNT(*) FROM event_intelligence_revisions").fetchone()[0] == 1
    conn.close()


def test_macro_observation_requires_exact_registered_unit_and_ordered_timestamps():
    series = validate_series_definition(series_id="CPI", provider="official",
        unit="index points", frequency="MONTHLY", geography="US",
        seasonal_adjustment="SA", source_url="https://agency.example/data")
    observation = {"observation_date":"2026-01-01", "value":"312.4", "unit":"index points",
        "source_ts":"2026-02-01T13:00:00Z", "received_at":"2026-02-01T13:01:00Z"}
    assert validate_macro_observation(observation, series)["validation_state"] == "VALIDATED_METADATA_ONLY"
    with pytest.raises(ValueError, match="macro_observation_unit_mismatch"):
        validate_macro_observation({**observation, "unit":"percent"}, series)


def test_macro_database_as_of_reader_uses_existing_vintage_rows():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    conn.execute("INSERT INTO external_markets(id,market_type,name,created_at,updated_at) VALUES('macro','macro','Macro','2026-01-01','2026-01-01')")
    conn.execute("""INSERT INTO external_instruments
        (id,market_id,symbol,name,instrument_type,price_type,unit,coverage_status,created_at,updated_at)
        VALUES('CPI','macro','CPI','Consumer Price Index','macro','macro_value','index points','PARTIAL','2026-01-01','2026-01-01')""")
    conn.execute("""INSERT INTO macro_data
        (id,instrument_id,source_id,data_category,observation_date,value,unit,source_ts,received_at,realtime_start,realtime_end)
        VALUES('v1','CPI','fred','economic','2026-01-01',312.0,'index points','2026-02-01T13:00:00Z','2026-02-01T13:01:00Z','2026-02-01','2026-02-28')""")
    conn.execute("""INSERT INTO macro_data
        (id,instrument_id,source_id,data_category,observation_date,value,unit,source_ts,received_at,realtime_start,realtime_end)
        VALUES('v2','CPI','fred','economic','2026-01-01',312.4,'index points','2026-03-01T13:00:00Z','2026-03-01T13:01:00Z','2026-03-01','9999-12-31')""")
    early = fetch_macro_vintages_as_of(conn, instrument_id="CPI", source_id="fred", as_of="2026-02-15T00:00:00Z")
    late = fetch_macro_vintages_as_of(conn, instrument_id="CPI", source_id="fred", as_of="2026-03-15T00:00:00Z")
    assert early[0]["value"] == 312.0
    assert late[0]["value"] == 312.4
    conn.close()


def test_rss_registered_fetch_rejects_gdelt_source_type():
    import httpx
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    register_news_source(conn, source_id="gdelt", display_name="GDELT", source_type="GDELT",
        base_url="https://api.gdeltproject.org/api/v2/doc/doc", created_at="2026-12-30T12:00:00Z",
        enabled=True, source_family="gdelt")
    client = httpx.Client(transport=httpx.MockTransport(lambda request:
        httpx.Response(200, headers={"content-type":"application/rss+xml"}, content=b"<rss/>")))
    with pytest.raises(FeedFetchError, match="news_source_type_not_rss_atom"):
        RSSFeedClient(client=client).fetch_registered_items(conn, source_id="gdelt",
            received_at="2026-12-30T12:00:00Z")
    client.close()
    conn.close()



def test_news_source_access_requires_explicit_terms_review_before_registered_fetch():
    import httpx
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    register_news_source(conn, source_id="reviewed-rss", display_name="Reviewed RSS",
        source_type="RSS", base_url="https://publisher.example/feed",
        terms_url="https://publisher.example/terms",
        created_at="2026-12-31T10:00:00Z", enabled=True, source_family="publisher")
    client = httpx.Client(transport=httpx.MockTransport(lambda request:
        httpx.Response(200, headers={"content-type":"application/rss+xml"},
            content=b"<rss><channel><item><title>Headline</title><link>https://publisher.example/a</link></item></channel></rss>")))
    fetcher = RSSFeedClient(client=client)
    with pytest.raises(FeedFetchError, match="news_source_access_review_required"):
        fetcher.fetch_registered_items(conn, source_id="reviewed-rss",
            received_at="2026-12-31T10:01:00Z")
    review_news_source_access(conn, source_id="reviewed-rss", decision="APPROVED",
        reviewed_at="2026-12-31T10:02:00Z", reviewer="owner-approved-review",
        notes="Terms and permitted feed access reviewed.")
    items, metadata = fetcher.fetch_registered_items(conn, source_id="reviewed-rss",
        received_at="2026-12-31T10:03:00Z")
    assert len(items) == 1
    assert items[0]["origin"] == "LIVE"
    assert items[0]["data_state"] == "LIVE"
    assert metadata["http_status"] == 200
    client.close()
    conn.close()


def test_news_source_access_approval_requires_terms_url_and_reviewer():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    register_news_source(conn, source_id="no-terms", display_name="No terms",
        source_type="RSS", base_url="https://publisher.example/feed",
        created_at="2026-12-31T10:00:00Z", enabled=True)
    with pytest.raises(ValueError, match="news_source_terms_url_required"):
        review_news_source_access(conn, source_id="no-terms", decision="APPROVED",
            reviewed_at="2026-12-31T10:01:00Z", reviewer="owner")
    with pytest.raises(ValueError, match="news_source_access_reviewer_required"):
        review_news_source_access(conn, source_id="no-terms", decision="PENDING",
            reviewed_at="2026-12-31T10:01:00Z", reviewer=" ")
    conn.close()


def test_approved_rss_batch_ingestion_is_idempotent_and_reports_point_in_time_only():
    import httpx
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    register_news_source(conn, source_id="batch-rss", display_name="Batch RSS",
        source_type="RSS", base_url="https://publisher.example/feed",
        terms_url="https://publisher.example/terms",
        created_at="2026-12-31T10:00:00Z", enabled=True, source_family="publisher")
    review_news_source_access(conn, source_id="batch-rss", decision="APPROVED",
        reviewed_at="2026-12-31T10:01:00Z", reviewer="owner",
        notes="Terms reviewed for feed metadata ingestion.")
    payload = b"<rss><channel><item><guid>story-1</guid><title>Headline</title><link>https://publisher.example/a</link></item></channel></rss>"
    client = httpx.Client(transport=httpx.MockTransport(lambda request:
        httpx.Response(200, headers={"content-type":"application/rss+xml"}, content=payload)))
    fetcher = RSSFeedClient(client=client)
    first = ingest_approved_rss_sources(conn, received_at="2026-12-31T10:02:00Z", fetcher=fetcher)
    second = ingest_approved_rss_sources(conn, received_at="2026-12-31T10:03:00Z", fetcher=fetcher)
    assert first["sources_succeeded"] == 1
    assert first["results"][0]["items_inserted"] == 1
    assert first["continuity"] == "NOT_PROVEN"
    assert second["results"][0]["items_unchanged"] == 1
    assert conn.execute("SELECT COUNT(*) FROM news_intelligence_items").fetchone()[0] == 1
    client.close()
    conn.close()



def test_news_source_endpoint_or_terms_change_invalidates_prior_access_approval():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    args = dict(source_id="change-review", display_name="Publisher", source_type="RSS",
        base_url="https://publisher.example/feed", terms_url="https://publisher.example/terms-v1",
        created_at="2026-12-31T10:00:00Z", enabled=True, source_family="publisher")
    register_news_source(conn, **args)
    review_news_source_access(conn, source_id="change-review", decision="APPROVED",
        reviewed_at="2026-12-31T10:01:00Z", reviewer="owner")
    register_news_source(conn, **{**args, "terms_url":"https://publisher.example/terms-v2",
        "created_at":"2026-12-31T10:02:00Z"})
    row = conn.execute("SELECT access_review_state,access_reviewed_at,access_reviewer FROM news_sources WHERE source_id='change-review'").fetchone()
    assert tuple(row) == ("UNREVIEWED", None, None)
    conn.close()



def test_macro_series_registry_is_versioned_and_requires_append_only_access_approval():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    args = dict(series_id="US_CPI", definition_version=1, provider="FRED",
        native_series_id="CPIAUCSL", display_name="US CPI",
        unit="index points", frequency="MONTHLY", geography="US",
        seasonal_adjustment="SA", source_url="HTTPS://FRED.STLOUISFED.ORG:443/series/CPIAUCSL#overview",
        terms_url="https://fred.stlouisfed.org/docs/api/terms_of_use.html",
        created_at="2026-12-31T12:00:00Z", scale="1")
    registered = register_macro_series(conn, **args)
    assert registered["definition_version"] == 1
    assert registered["source_url"] == "https://fred.stlouisfed.org/series/CPIAUCSL"
    assert list_approved_macro_series(conn) == []
    review_macro_series_access(conn, review_id="review-1", series_id="US_CPI",
        definition_version=1, decision="APPROVED", reviewed_at="2026-12-31T12:01:00Z",
        reviewer="owner", notes="Public series and terms reviewed.")
    approved = list_approved_macro_series(conn)
    assert len(approved) == 1
    assert approved[0]["native_series_id"] == "CPIAUCSL"
    review_macro_series_access(conn, review_id="review-2", series_id="US_CPI",
        definition_version=1, decision="REJECTED", reviewed_at="2026-12-31T12:02:00Z",
        reviewer="owner", notes="Access review withdrawn pending re-check.")
    assert list_approved_macro_series(conn) == []
    assert conn.execute("SELECT COUNT(*) FROM macro_series_access_reviews").fetchone()[0] == 2
    conn.close()


def test_macro_series_definition_versions_are_immutable_and_validate_scale():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    args = dict(series_id="POLICY_RATE", definition_version=1, provider="FRED",
        native_series_id="FEDFUNDS", display_name="Federal Funds Rate",
        unit="percent", frequency="MONTHLY", geography="US",
        seasonal_adjustment="NSA", source_url="https://fred.stlouisfed.org/series/FEDFUNDS",
        terms_url="https://fred.stlouisfed.org/docs/api/terms_of_use.html",
        created_at="2026-12-31T12:00:00Z")
    register_macro_series(conn, **args)
    with pytest.raises(ValueError, match="macro_series_definition_version_immutable"):
        register_macro_series(conn, **args)
    with pytest.raises(ValueError, match="macro_series_scale_invalid"):
        register_macro_series(conn, **{**args, "definition_version":2, "scale":"0"})
    with pytest.raises(ValueError, match="macro_series_source_or_terms_url_invalid"):
        register_macro_series(conn, **{**args, "definition_version":3,
            "source_url":"http://127.0.0.1/private"})
    conn.close()


def test_macro_series_review_rejects_unknown_definition_and_naive_time():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    with pytest.raises(ValueError, match="macro_series_definition_not_registered"):
        review_macro_series_access(conn, review_id="missing", series_id="MISSING",
            definition_version=1, decision="APPROVED",
            reviewed_at="2026-12-31T12:00:00Z", reviewer="owner")
    conn.close()



def test_macro_series_registry_migration_is_additive_and_idempotent():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    applied = apply_migrations(conn)
    assert 12 in applied
    assert apply_migrations(conn) == []
    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"macro_series_registry", "macro_series_access_reviews"} <= tables
    conn.close()



def test_macro_series_registry_never_falls_back_to_older_approved_definition():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    common = dict(series_id="GDP", provider="FRED", native_series_id="GDP",
        display_name="Gross Domestic Product", unit="billions USD",
        frequency="QUARTERLY", geography="US", seasonal_adjustment="SA",
        source_url="https://fred.stlouisfed.org/series/GDP",
        terms_url="https://fred.stlouisfed.org/docs/api/terms_of_use.html",
        created_at="2026-12-31T12:00:00Z")
    register_macro_series(conn, definition_version=1, **common)
    review_macro_series_access(conn, review_id="gdp-v1", series_id="GDP",
        definition_version=1, decision="APPROVED", reviewed_at="2026-12-31T12:01:00Z",
        reviewer="owner")
    assert [x["definition_version"] for x in list_approved_macro_series(conn)] == [1]
    register_macro_series(conn, definition_version=2, **{**common, "unit":"millions USD"})
    # The latest definition is unreviewed, so v1 must not silently become current again.
    assert list_approved_macro_series(conn) == []
    review_macro_series_access(conn, review_id="gdp-v2", series_id="GDP",
        definition_version=2, decision="APPROVED", reviewed_at="2026-12-31T12:02:00Z",
        reviewer="owner")
    assert [x["definition_version"] for x in list_approved_macro_series(conn)] == [2]
    conn.close()



def test_event_news_links_are_append_only_reviewable_and_source_resolved():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    register_news_source(conn, source_id="publisher", display_name="Publisher",
        source_type="RSS", base_url="https://publisher.example/feed",
        terms_url="https://publisher.example/terms",
        created_at="2026-12-31T12:00:00Z", source_family="publisher-family")
    item = normalize_news_item(source_id="publisher", title="Public filing",
        url="https://publisher.example/filing",
        received_at="2026-12-31T12:01:00Z")
    persist_news_item(conn, item)
    event = validate_event_record(event_id="event-1", event_type="regulatory",
        factual_description="A public filing was reported.",
        first_seen_at="2026-12-31T12:00:00Z", received_at="2026-12-31T12:02:00Z",
        evidence=[])
    persist_event_record(conn, event, category="regulatory",
        recorded_at="2026-12-31T12:03:00Z")
    assert record_event_news_link(conn, event_id="event-1", item_id=item["item_id"],
        match_method="TOPIC_CANDIDATE", rationale="Candidate topic overlap.",
        recorded_at="2026-12-31T12:04:00Z") == "INSERTED"
    assert record_event_news_link(conn, event_id="event-1", item_id=item["item_id"],
        match_method="TOPIC_CANDIDATE", rationale="Candidate topic overlap.",
        recorded_at="2026-12-31T12:05:00Z") == "UNCHANGED"
    with pytest.raises(ValueError, match="event_news_link_reviewer_required"):
        record_event_news_link(conn, event_id="event-1", item_id=item["item_id"],
            match_method="MANUAL_REVIEW", rationale="Reviewed association.",
            recorded_at="2026-12-31T12:06:00Z", link_state="REVIEWED")
    assert record_event_news_link(conn, event_id="event-1", item_id=item["item_id"],
        match_method="MANUAL_REVIEW", rationale="Reviewer confirmed this association.",
        recorded_at="2026-12-31T12:07:00Z", link_state="REVIEWED",
        reviewer="owner") == "REVISED"
    latest = latest_event_news_links(conn, event_id="event-1")
    assert len(latest) == 1
    assert latest[0]["link_state"] == "REVIEWED"
    assert latest[0]["source_family_snapshot"] == "publisher-family"
    assert conn.execute("SELECT COUNT(*) FROM event_news_links").fetchone()[0] == 2
    conn.close()


def test_event_news_link_rejects_missing_event_or_news_item():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    apply_migrations(conn)
    with pytest.raises(ValueError, match="event_news_event_not_found"):
        record_event_news_link(conn, event_id="missing", item_id="missing",
            match_method="ENTITY_CANDIDATE", rationale="Candidate only.",
            recorded_at="2026-12-31T12:00:00Z")
    conn.close()



def test_event_news_links_migration_is_additive_and_idempotent():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    applied = apply_migrations(conn)
    assert 13 in applied
    assert apply_migrations(conn) == []
    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert "event_news_links" in tables
    conn.close()



def test_event_public_context_redacts_structured_operational_fields_and_marked_text():
    safe = sanitize_event_public_context({
        "event_id":"event-safe",
        "factual_description":"A public event was reported.",
        "operational_detail":"restricted material",
        "affected_entities":[{"entity_id":"institution-1"}],
        "impact_hypotheses":[{"hypothesis":"May affect policy", "rationale":"Public notice"}],
    })
    assert "operational_detail" not in safe
    assert safe["safety_redaction_state"] == "REDACTED"
    assert safe["redacted_field_paths"] == ["event.operational_detail"]
    marked = sanitize_event_public_context({
        "event_id":"event-marked",
        "factual_description":"A report included weapon details and an action sequence.",
    })
    assert marked["factual_description"] == "[REDACTED_OPERATIONAL_DETAIL]"
    assert marked["safety_filter_version"] == "1"


def test_event_public_context_removes_casualty_rollups_for_multi_event_views():
    safe = sanitize_event_public_context({
        "event_id":"rollup",
        "casualty_count":12,
        "casualties":{"killed":4,"injured":8},
        "factual_description":"High-level public context.",
    }, multi_event_rollup=True)
    assert "casualty_count" not in safe
    assert "casualties" not in safe
    assert safe["safety_redaction_state"] == "REDACTED"
