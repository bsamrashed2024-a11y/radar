-- B03 Unit 16: immutable, versioned macro series definitions and append-only access reviews.
CREATE TABLE macro_series_registry (
  series_id TEXT NOT NULL,
  definition_version INTEGER NOT NULL CHECK (definition_version > 0),
  provider TEXT NOT NULL,
  native_series_id TEXT NOT NULL,
  display_name TEXT NOT NULL,
  definition TEXT,
  geography TEXT NOT NULL,
  unit TEXT NOT NULL,
  scale TEXT NOT NULL DEFAULT '1',
  currency TEXT,
  frequency TEXT NOT NULL CHECK (frequency IN ('DAILY','WEEKLY','MONTHLY','QUARTERLY','ANNUAL','IRREGULAR')),
  seasonal_adjustment TEXT NOT NULL CHECK (seasonal_adjustment IN ('SA','NSA','NOT_APPLICABLE','UNVERIFIED')),
  source_url TEXT NOT NULL,
  terms_url TEXT NOT NULL,
  created_at TEXT NOT NULL,
  PRIMARY KEY(series_id, definition_version)
);
CREATE INDEX idx_macro_series_provider_native
  ON macro_series_registry(provider,native_series_id,definition_version);

CREATE TABLE macro_series_access_reviews (
  review_id TEXT PRIMARY KEY,
  series_id TEXT NOT NULL,
  definition_version INTEGER NOT NULL,
  decision TEXT NOT NULL CHECK (decision IN ('APPROVED','REJECTED','PENDING')),
  reviewed_at TEXT NOT NULL,
  reviewer TEXT NOT NULL,
  notes TEXT,
  FOREIGN KEY(series_id,definition_version)
    REFERENCES macro_series_registry(series_id,definition_version)
);
CREATE INDEX idx_macro_series_reviews_latest
  ON macro_series_access_reviews(series_id,definition_version,reviewed_at,review_id);
