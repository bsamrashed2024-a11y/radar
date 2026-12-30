-- B03 additive intelligence records. Legacy news/global_events and macro_data remain intact.
CREATE TABLE news_sources (
  source_id TEXT PRIMARY KEY,
  display_name TEXT NOT NULL,
  source_type TEXT NOT NULL CHECK (source_type IN ('RSS','ATOM','GDELT','OFFICIAL','OTHER')),
  source_tier TEXT NOT NULL DEFAULT 'UNVERIFIED' CHECK (source_tier IN ('PRIMARY','TIER_1','TIER_2','UNVERIFIED')),
  source_family TEXT NOT NULL DEFAULT 'UNVERIFIED',
  base_url TEXT NOT NULL,
  terms_url TEXT,
  may_store_full_text INTEGER NOT NULL DEFAULT 0 CHECK (may_store_full_text IN (0,1)),
  enabled INTEGER NOT NULL DEFAULT 0 CHECK (enabled IN (0,1)),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE news_intelligence_items (
  item_id TEXT PRIMARY KEY,
  source_id TEXT NOT NULL REFERENCES news_sources(source_id),
  source_native_id TEXT,
  canonical_url TEXT NOT NULL,
  title TEXT NOT NULL,
  summary TEXT,
  language TEXT,
  published_at TEXT,
  updated_at TEXT,
  first_seen_at TEXT NOT NULL,
  received_at TEXT NOT NULL,
  ingested_at TEXT NOT NULL,
  content_hash TEXT NOT NULL,
  duplicate_key TEXT NOT NULL,
  duplicate_cluster_id TEXT,
  verification_state TEXT NOT NULL DEFAULT 'UNASSESSED'
    CHECK (verification_state IN ('UNASSESSED','SINGLE_SOURCE','CORROBORATED','OFFICIAL_PRIMARY_SOURCE','DISPUTED','RETRACTED','UNAVAILABLE')),
  origin TEXT NOT NULL CHECK (origin IN ('LIVE','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED')),
  data_state TEXT NOT NULL CHECK (data_state IN ('LIVE','DELAYED','PARTIAL','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED','UNAVAILABLE')),
  metadata_json TEXT NOT NULL DEFAULT '{}',
  UNIQUE(source_id, source_native_id)
);
CREATE INDEX idx_news_intel_published ON news_intelligence_items(published_at);
CREATE INDEX idx_news_intel_duplicate ON news_intelligence_items(duplicate_key);
CREATE INDEX idx_news_intel_received ON news_intelligence_items(received_at);

CREATE TABLE event_intelligence (
  event_id TEXT PRIMARY KEY,
  event_type TEXT NOT NULL,
  category TEXT NOT NULL,
  factual_description TEXT NOT NULL,
  occurred_at TEXT,
  announced_at TEXT,
  first_seen_at TEXT NOT NULL,
  received_at TEXT NOT NULL,
  evidence_state TEXT NOT NULL CHECK (evidence_state IN ('UNVERIFIED','REPORTED','CORROBORATED','OFFICIAL_CONFIRMED','DISPUTED','RETRACTED','RESOLVED')),
  state_reason TEXT,
  source_refs_json TEXT NOT NULL DEFAULT '[]',
  affected_entities_json TEXT NOT NULL DEFAULT '[]',
  impact_hypotheses_json TEXT NOT NULL DEFAULT '[]',
  revision INTEGER NOT NULL DEFAULT 1 CHECK (revision > 0),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX idx_event_intel_occurred ON event_intelligence(occurred_at);
CREATE INDEX idx_event_intel_state ON event_intelligence(evidence_state);


-- Append-only revision history; current rows are query projections only.
CREATE TABLE news_item_revisions (
  item_id TEXT NOT NULL REFERENCES news_intelligence_items(item_id),
  revision INTEGER NOT NULL CHECK (revision > 0),
  content_hash TEXT NOT NULL,
  snapshot_json TEXT NOT NULL,
  recorded_at TEXT NOT NULL,
  PRIMARY KEY(item_id, revision)
);
CREATE INDEX idx_news_revisions_recorded ON news_item_revisions(recorded_at);

CREATE TABLE event_intelligence_revisions (
  event_id TEXT NOT NULL REFERENCES event_intelligence(event_id),
  revision INTEGER NOT NULL CHECK (revision > 0),
  evidence_state TEXT NOT NULL,
  snapshot_json TEXT NOT NULL,
  recorded_at TEXT NOT NULL,
  PRIMARY KEY(event_id, revision)
);
CREATE INDEX idx_event_revisions_recorded ON event_intelligence_revisions(recorded_at);


-- Macro release calendar and immutable revision history.
CREATE TABLE macro_release_events (
  release_id TEXT PRIMARY KEY,
  series_id TEXT NOT NULL,
  provider TEXT NOT NULL,
  scheduled_at_utc TEXT NOT NULL,
  source_timezone TEXT NOT NULL,
  actual_release_at TEXT,
  received_at TEXT NOT NULL,
  state TEXT NOT NULL CHECK (state IN ('SCHEDULED','RELEASED','DELAYED','CANCELLED','UNKNOWN')),
  source_reference TEXT,
  revision INTEGER NOT NULL DEFAULT 1 CHECK (revision > 0)
);
CREATE INDEX idx_macro_release_scheduled ON macro_release_events(scheduled_at_utc);
CREATE TABLE macro_release_revisions (
  release_id TEXT NOT NULL REFERENCES macro_release_events(release_id),
  revision INTEGER NOT NULL CHECK (revision > 0),
  state TEXT NOT NULL,
  snapshot_json TEXT NOT NULL,
  recorded_at TEXT NOT NULL,
  PRIMARY KEY(release_id, revision)
);
