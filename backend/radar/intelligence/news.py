"""Deterministic news normalization and duplicate-candidate identification.

This module never fetches network content and never asserts that a story is true.
Provider adapters must supply source identity and receipt timestamps explicitly.
"""
from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit

VERIFICATION_STATES = {
    "UNASSESSED", "SINGLE_SOURCE", "CORROBORATED", "OFFICIAL_PRIMARY_SOURCE",
    "DISPUTED", "RETRACTED", "UNAVAILABLE",
}
ORIGINS = {"LIVE", "MOCK", "TEST_FIXTURE", "ADAPTER_REQUIRED"}
DATA_STATES = {"LIVE", "DELAYED", "PARTIAL", "MOCK", "TEST_FIXTURE", "ADAPTER_REQUIRED", "UNAVAILABLE"}


def parse_utc(value: str | datetime, *, field: str) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str) and value.strip():
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(f"{field}_invalid_timestamp") from exc
    else:
        raise ValueError(f"{field}_missing_timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}_naive_timestamp")
    return parsed.astimezone(timezone.utc)


def utc_iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def canonicalize_url(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("news_url_missing")
    parsed = urlsplit(value.strip())
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
        raise ValueError("news_url_invalid")
    if parsed.username or parsed.password:
        raise ValueError("news_url_credentials_forbidden")
    host = parsed.hostname.lower()
    import ipaddress
    if host == "localhost" or host.endswith((".localhost", ".local", ".internal")):
        raise ValueError("news_url_host_forbidden")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
    if address is not None and not address.is_global:
        raise ValueError("news_url_host_forbidden")
    port = parsed.port
    netloc = host if port is None or (parsed.scheme.lower(), port) in {("http", 80), ("https", 443)} else f"{host}:{port}"
    path = parsed.path or "/"
    return urlunsplit((parsed.scheme.lower(), netloc, path, parsed.query, ""))


def normalize_news_item(*, source_id: str, title: str, url: str,
                        received_at: str | datetime, published_at: str | datetime | None = None,
                        source_native_id: str | None = None, summary: str | None = None,
                        language: str | None = None, updated_at: str | datetime | None = None,
                        first_seen_at: str | datetime | None = None,
                        verification_state: str = "UNASSESSED", origin: str = "ADAPTER_REQUIRED",
                        data_state: str = "ADAPTER_REQUIRED", source_tier: str = "UNVERIFIED") -> dict:
    if not isinstance(source_id, str) or not source_id.strip():
        raise ValueError("news_source_id_required")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("news_title_required")
    if verification_state not in VERIFICATION_STATES:
        raise ValueError("news_verification_state_invalid")
    if origin not in ORIGINS or data_state not in DATA_STATES:
        raise ValueError("news_origin_or_data_state_invalid")
    received = parse_utc(received_at, field="received_at")
    published = parse_utc(published_at, field="published_at") if published_at is not None else None
    updated = parse_utc(updated_at, field="updated_at") if updated_at is not None else None
    first_seen = parse_utc(first_seen_at, field="first_seen_at") if first_seen_at is not None else received
    canonical_url = canonicalize_url(url)
    normalized_title = re.sub(r"\s+", " ", title).strip().casefold()
    content_hash = hashlib.sha256((normalized_title + "\\n" + (summary or "").strip()).encode("utf-8")).hexdigest()
    if source_native_id:
        identity = f"{source_id}\\x00{source_native_id}"
    else:
        identity = f"{source_id}\\x00{canonical_url}"
    item_id = hashlib.sha256(identity.encode("utf-8")).hexdigest()
    # Candidate only: never auto-merge different publisher reports based on a title match.
    if canonical_url:
        duplicate_key = hashlib.sha256(("url\\x00" + canonical_url).encode("utf-8")).hexdigest()
    else:
        date_key = published.date().isoformat() if published else "unknown-date"
        duplicate_key = hashlib.sha256((f"title\\x00{normalized_title}\\x00{date_key}").encode("utf-8")).hexdigest()
    return {
        "item_id": item_id, "source_id": source_id.strip(), "source_native_id": source_native_id,
        "canonical_url": canonical_url, "title": title.strip(), "summary": summary,
        "language": language, "published_at": utc_iso(published) if published else None,
        "updated_at": utc_iso(updated) if updated else None, "first_seen_at": utc_iso(first_seen),
        "received_at": utc_iso(received), "ingested_at": utc_iso(received),
        "content_hash": content_hash, "duplicate_key": duplicate_key,
        "verification_state": verification_state, "origin": origin, "data_state": data_state,
        "source_tier": source_tier,
        "timestamp_warning": "PUBLISHED_AFTER_RECEIPT" if published and published > received else None,
    }



def register_news_source(conn, *, source_id: str, display_name: str, source_type: str,
                         base_url: str, created_at: str, source_tier: str = "UNVERIFIED",
                         terms_url: str | None = None, may_store_full_text: bool = False,
                         enabled: bool = False, source_family: str = "UNVERIFIED") -> None:
    canonical_base = canonicalize_url(base_url)
    if terms_url is not None:
        terms_url = canonicalize_url(terms_url)
    if not isinstance(display_name, str) or not display_name.strip():
        raise ValueError("news_source_display_name_required")
    if source_type not in {"RSS", "ATOM", "GDELT", "OFFICIAL", "OTHER"}:
        raise ValueError("news_source_type_invalid")
    if source_tier not in {"PRIMARY", "TIER_1", "TIER_2", "UNVERIFIED"}:
        raise ValueError("news_source_tier_invalid")
    if not isinstance(source_family, str) or not source_family.strip():
        raise ValueError("news_source_family_required")
    stamp = utc_iso(parse_utc(created_at, field="created_at"))
    existing = conn.execute(
        "SELECT base_url,terms_url,source_type FROM news_sources WHERE source_id=?", (source_id,)
    ).fetchone()
    review_reset = existing is not None and (
        existing["base_url"] != canonical_base
        or existing["terms_url"] != terms_url
        or existing["source_type"] != source_type
    )
    conn.execute(
        """INSERT INTO news_sources
           (source_id,display_name,source_type,source_tier,source_family,base_url,terms_url,
            may_store_full_text,enabled,created_at,updated_at)
           VALUES(?,?,?,?,?,?,?,?,?,?,?)
           ON CONFLICT(source_id) DO UPDATE SET
             display_name=excluded.display_name,source_type=excluded.source_type,
             source_tier=excluded.source_tier,source_family=excluded.source_family,base_url=excluded.base_url,
             terms_url=excluded.terms_url,may_store_full_text=excluded.may_store_full_text,
             enabled=excluded.enabled,updated_at=excluded.updated_at,
             access_review_state=CASE WHEN ? THEN 'UNREVIEWED' ELSE news_sources.access_review_state END,
             access_reviewed_at=CASE WHEN ? THEN NULL ELSE news_sources.access_reviewed_at END,
             access_reviewer=CASE WHEN ? THEN NULL ELSE news_sources.access_reviewer END,
             access_notes=CASE WHEN ? THEN NULL ELSE news_sources.access_notes END""",
        (source_id, display_name, source_type, source_tier, source_family.strip(), canonical_base, terms_url,
         int(may_store_full_text), int(enabled), stamp, stamp,
         int(review_reset), int(review_reset), int(review_reset), int(review_reset)),
    )


def persist_news_item(conn, item: dict) -> str:
    """Idempotently insert a news item and append a revision when its content changes."""
    required = {"item_id", "source_id", "canonical_url", "title", "content_hash",
                "duplicate_key", "first_seen_at", "received_at", "ingested_at", "origin", "data_state"}
    if not required <= item.keys():
        raise ValueError("news_item_required_fields_missing")
    source = conn.execute("SELECT 1 FROM news_sources WHERE source_id=?", (item["source_id"],)).fetchone()
    if source is None:
        raise ValueError("news_source_not_registered")
    import json
    snapshot = json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    existing = conn.execute("SELECT content_hash,canonical_url,duplicate_key,title,summary,language,published_at,updated_at,verification_state,origin,data_state FROM news_intelligence_items WHERE item_id=?", (item["item_id"],)).fetchone()
    if existing is None:
        conn.execute(
            """INSERT INTO news_intelligence_items
               (item_id,source_id,source_native_id,canonical_url,title,summary,language,
                published_at,updated_at,first_seen_at,received_at,ingested_at,content_hash,
                duplicate_key,verification_state,origin,data_state,metadata_json)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (item["item_id"], item["source_id"], item.get("source_native_id"), item["canonical_url"],
             item["title"], item.get("summary"), item.get("language"), item.get("published_at"),
             item.get("updated_at"), item["first_seen_at"], item["received_at"], item["ingested_at"],
             item["content_hash"], item["duplicate_key"], item.get("verification_state", "UNASSESSED"),
             item["origin"], item["data_state"], json.dumps({"source_tier": item.get("source_tier", "UNVERIFIED")}, sort_keys=True)),
        )
        conn.execute(
            "INSERT INTO news_item_revisions(item_id,revision,content_hash,snapshot_json,recorded_at) VALUES(?,?,?,?,?)",
            (item["item_id"], 1, item["content_hash"], snapshot, item["ingested_at"]),
        )
        return "INSERTED"
    comparable = ("content_hash","canonical_url","duplicate_key","title","summary","language","published_at","updated_at","verification_state","origin","data_state")
    if all(existing[key] == item.get(key) for key in comparable):
        return "UNCHANGED"
    revision = conn.execute("SELECT COALESCE(MAX(revision),0)+1 FROM news_item_revisions WHERE item_id=?",
                            (item["item_id"],)).fetchone()[0]
    conn.execute(
        "INSERT INTO news_item_revisions(item_id,revision,content_hash,snapshot_json,recorded_at) VALUES(?,?,?,?,?)",
        (item["item_id"], revision, item["content_hash"], snapshot, item["ingested_at"]),
    )
    conn.execute(
        """UPDATE news_intelligence_items SET canonical_url=?,title=?,summary=?,language=?,published_at=?,updated_at=?,
           received_at=?,ingested_at=?,content_hash=?,duplicate_key=?,verification_state=?,
           origin=?,data_state=? WHERE item_id=?""",
        (item["canonical_url"], item["title"], item.get("summary"), item.get("language"), item.get("published_at"),
         item.get("updated_at"), item["received_at"], item["ingested_at"], item["content_hash"],
         item["duplicate_key"], item.get("verification_state", "UNASSESSED"), item["origin"],
         item["data_state"], item["item_id"]),
    )
    return "REVISED"


def _xml_local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].casefold()


def _xml_child_text(node, names: set[str]) -> str | None:
    for child in list(node):
        if _xml_local_name(child.tag) in names and child.text:
            return child.text.strip()
    return None


def _published_to_iso(value: str | None) -> str | None:
    if not value:
        return None
    try:
        return utc_iso(parse_utc(value, field="published_at"))
    except ValueError:
        from email.utils import parsedate_to_datetime
        try:
            parsed = parsedate_to_datetime(value)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("news_published_at_invalid") from exc
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("news_published_at_naive")
        return utc_iso(parsed.astimezone(timezone.utc))


def parse_feed_payload(payload: bytes | str, *, source_id: str, received_at: str | datetime,
                       source_tier: str = "UNVERIFIED", origin: str = "ADAPTER_REQUIRED",
                       data_state: str = "ADAPTER_REQUIRED",
                       may_store_summary: bool = False) -> list[dict]:
    """Parse RSS 2.0 or Atom XML fixture/payload; no HTTP request is performed."""
    import xml.etree.ElementTree as ET
    raw = payload.encode("utf-8") if isinstance(payload, str) else payload
    if not isinstance(raw, bytes) or not raw or len(raw) > 2 * 1024 * 1024:
        raise ValueError("news_feed_payload_size_invalid")
    upper = raw.upper()
    if b"<!DOCTYPE" in upper or b"<!ENTITY" in upper:
        raise ValueError("news_feed_dtd_forbidden")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        raise ValueError("news_feed_xml_invalid") from exc
    if _xml_local_name(root.tag) not in {"rss", "feed", "rdf"}:
        raise ValueError("news_feed_root_invalid")
    nodes = [node for node in root.iter() if _xml_local_name(node.tag) in {"item", "entry"}]
    items = []
    for node in nodes:
        title = _xml_child_text(node, {"title"})
        if not title:
            continue
        link = None
        native_id = _xml_child_text(node, {"guid", "id"})
        for child in list(node):
            if _xml_local_name(child.tag) == "link":
                link = child.attrib.get("href") or child.text
                if link:
                    break
        if not link:
            continue
        published = _published_to_iso(_xml_child_text(node, {"pubdate", "published", "updated", "date"}))
        summary = _xml_child_text(node, {"description", "summary", "content", "encoded"})
        language = node.attrib.get("{http://www.w3.org/XML/1998/namespace}lang") or root.attrib.get("{http://www.w3.org/XML/1998/namespace}lang")
        items.append(normalize_news_item(
            source_id=source_id, source_native_id=native_id, title=title, url=link.strip(),
            summary=summary if may_store_summary else None, language=language, published_at=published, received_at=received_at,
            source_tier=source_tier, origin=origin, data_state=data_state,
        ))
    return items


def parse_gdelt_payload(payload: dict, *, source_id: str, received_at: str | datetime,
                        origin: str = "ADAPTER_REQUIRED", data_state: str = "ADAPTER_REQUIRED") -> list[dict]:
    """Normalize GDELT DOC API article records without assigning truth or impact."""
    if not isinstance(payload, dict) or not isinstance(payload.get("articles"), list):
        raise ValueError("gdelt_payload_articles_required")
    results = []
    for article in payload["articles"]:
        if not isinstance(article, dict):
            continue
        url = article.get("url")
        title = article.get("title")
        if not url or not title:
            continue
        seen = article.get("seendate")
        published = None
        if seen:
            try:
                published = datetime.strptime(seen, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
            except (TypeError, ValueError):
                raise ValueError("gdelt_seendate_invalid")
        domain = article.get("domain")
        results.append(normalize_news_item(
            source_id=source_id, source_native_id=url, title=title, url=url,
            published_at=published, received_at=received_at, language=article.get("language"),
            origin=origin, data_state=data_state, source_tier="UNVERIFIED",
            summary=None if not domain else f"Publisher domain: {domain}",
        ))
    return results


class FeedFetchError(RuntimeError):
    """Public feed fetch failure with a stable, non-secret reason code."""


class RSSFeedClient:
    """Bounded RSS/Atom fetcher. Caller supplies receipt time and source registration."""

    ACCEPTED_CONTENT_TYPES = {
        "application/rss+xml", "application/atom+xml", "application/xml", "text/xml",
    }

    def __init__(self, *, client=None, timeout_seconds: float = 10.0,
                 max_bytes: int = 2 * 1024 * 1024):
        if timeout_seconds <= 0 or max_bytes <= 0:
            raise ValueError("news_fetch_limits_invalid")
        if client is None:
            import httpx
            client = httpx.Client(timeout=timeout_seconds, follow_redirects=False)
            self._owns_client = True
        else:
            self._owns_client = False
        self.client = client
        self.timeout_seconds = timeout_seconds
        self.max_bytes = max_bytes

    def close(self) -> None:
        if self._owns_client:
            self.client.close()

    def fetch(self, url: str) -> tuple[bytes, dict]:
        import httpx
        canonical_url = canonicalize_url(url)
        try:
            with self.client.stream("GET", canonical_url,
                    headers={"Accept": "application/atom+xml, application/rss+xml, application/xml, text/xml"},
                    timeout=self.timeout_seconds) as response:
                if response.status_code == 429:
                    raise FeedFetchError("rate_limited")
                if response.status_code == 403:
                    raise FeedFetchError("access_denied")
                if response.status_code == 451:
                    raise FeedFetchError("geo_blocked")
                if 300 <= response.status_code < 400:
                    raise FeedFetchError("redirect_requires_source_review")
                if response.status_code < 200 or response.status_code >= 300:
                    raise FeedFetchError(f"request_failed_http_{response.status_code}")
                content_type = response.headers.get("content-type", "").split(";", 1)[0].strip().lower()
                if content_type not in self.ACCEPTED_CONTENT_TYPES:
                    raise FeedFetchError("feed_content_type_unverified")
                chunks = []
                size = 0
                for chunk in response.iter_bytes():
                    size += len(chunk)
                    if size > self.max_bytes:
                        raise FeedFetchError("feed_payload_too_large")
                    chunks.append(chunk)
                payload = b"".join(chunks)
                if not payload:
                    raise FeedFetchError("feed_payload_empty")
                return payload, {
                    "http_status": response.status_code,
                    "content_type": content_type,
                    "received_bytes": size,
                    "final_url": str(response.url),
                }
        except FeedFetchError:
            raise
        except httpx.TimeoutException as exc:
            raise FeedFetchError("request_timeout") from exc
        except httpx.HTTPError as exc:
            raise FeedFetchError("request_failed") from exc

    def fetch_items(self, url: str, *, source_id: str, received_at: str | datetime,
                    source_tier: str = "UNVERIFIED", may_store_summary: bool = False,
                    origin: str = "ADAPTER_REQUIRED", data_state: str = "ADAPTER_REQUIRED") -> tuple[list[dict], dict]:
        payload, metadata = self.fetch(url)
        items = parse_feed_payload(payload, source_id=source_id, received_at=received_at,
            source_tier=source_tier, may_store_summary=may_store_summary,
            origin=origin, data_state=data_state)
        return items, metadata

    def fetch_registered_items(self, conn, *, source_id: str, received_at: str | datetime,
                               may_store_summary: bool = False) -> tuple[list[dict], dict]:
        row = conn.execute(
            "SELECT base_url,source_tier,source_type,enabled,terms_url,access_review_state FROM news_sources WHERE source_id=?",
            (source_id,),
        ).fetchone()
        if row is None:
            raise FeedFetchError("news_source_not_registered")
        if not row["enabled"]:
            raise FeedFetchError("news_source_disabled")
        if row["source_type"] not in {"RSS", "ATOM"}:
            raise FeedFetchError("news_source_type_not_rss_atom")
        if not row["terms_url"] or row["access_review_state"] != "APPROVED":
            raise FeedFetchError("news_source_access_review_required")
        return self.fetch_items(row["base_url"], source_id=source_id, received_at=received_at,
            source_tier=row["source_tier"], may_store_summary=may_store_summary,
            origin="LIVE", data_state="LIVE")


def review_news_source_access(conn, *, source_id: str, decision: str,
                              reviewed_at: str, reviewer: str, notes: str | None = None) -> None:
    """Record an explicit source-terms/access decision; approval requires a terms URL."""
    if decision not in {"APPROVED", "REJECTED", "PENDING"}:
        raise ValueError("news_source_access_decision_invalid")
    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError("news_source_access_reviewer_required")
    stamp = utc_iso(parse_utc(reviewed_at, field="access_reviewed_at"))
    row = conn.execute(
        "SELECT terms_url FROM news_sources WHERE source_id=?", (source_id,)
    ).fetchone()
    if row is None:
        raise ValueError("news_source_not_registered")
    if decision == "APPROVED" and not row["terms_url"]:
        raise ValueError("news_source_terms_url_required")
    conn.execute(
        """UPDATE news_sources SET access_review_state=?,access_reviewed_at=?,
           access_reviewer=?,access_notes=?,updated_at=? WHERE source_id=?""",
        (decision, stamp, reviewer.strip(), notes, stamp, source_id),
    )


def ingest_approved_rss_sources(conn, *, received_at: str | datetime,
                                fetcher: RSSFeedClient | None = None,
                                may_store_summary: bool = False) -> dict:
    """Run one bounded, source-isolated RSS/Atom batch; this is not a scheduler or continuity claim."""
    stamp = utc_iso(parse_utc(received_at, field="received_at"))
    owns_fetcher = fetcher is None
    active_fetcher = fetcher or RSSFeedClient()
    results = []
    try:
        sources = conn.execute(
            """SELECT source_id FROM news_sources
               WHERE enabled=1 AND source_type IN ('RSS','ATOM')
                 AND terms_url IS NOT NULL AND access_review_state='APPROVED'
               ORDER BY source_id"""
        ).fetchall()
        for source in sources:
            source_id = source["source_id"]
            try:
                items, metadata = active_fetcher.fetch_registered_items(
                    conn, source_id=source_id, received_at=stamp,
                    may_store_summary=may_store_summary,
                )
                outcomes = [persist_news_item(conn, item) for item in items]
                results.append({
                    "source_id": source_id, "state": "SUCCESS",
                    "items_received": len(items),
                    "items_inserted": outcomes.count("INSERTED"),
                    "items_revised": outcomes.count("REVISED"),
                    "items_unchanged": outcomes.count("UNCHANGED"),
                    "transport": "HTTP",
                    "continuity": "NOT_PROVEN",
                    "metadata": metadata,
                })
            except FeedFetchError as exc:
                results.append({"source_id": source_id, "state": "FAILED",
                                "reason": str(exc), "continuity": "NOT_PROVEN"})
            except (ValueError, TypeError) as exc:
                results.append({"source_id": source_id, "state": "REJECTED",
                                "reason": str(exc), "continuity": "NOT_PROVEN"})
        return {
            "batch_state": "COMPLETED_WITH_ERRORS" if any(x["state"] != "SUCCESS" for x in results) else "COMPLETED",
            "sources_considered": len(results),
            "sources_succeeded": sum(x["state"] == "SUCCESS" for x in results),
            "sources_failed": sum(x["state"] != "SUCCESS" for x in results),
            "continuity": "NOT_PROVEN",
            "results": results,
        }
    finally:
        if owns_fetcher:
            active_fetcher.close()
