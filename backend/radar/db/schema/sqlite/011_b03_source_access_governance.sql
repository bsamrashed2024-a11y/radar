-- B03 source access governance. Existing source rows remain unapproved until reviewed.
ALTER TABLE news_sources ADD COLUMN access_review_state TEXT NOT NULL DEFAULT 'UNREVIEWED'
  CHECK (access_review_state IN ('UNREVIEWED','PENDING','APPROVED','REJECTED'));
ALTER TABLE news_sources ADD COLUMN access_reviewed_at TEXT;
ALTER TABLE news_sources ADD COLUMN access_reviewer TEXT;
ALTER TABLE news_sources ADD COLUMN access_notes TEXT;
CREATE INDEX idx_news_sources_access_review
  ON news_sources(enabled,source_type,access_review_state);
