-- Unit 06 forward-only repair: permit explicit HTTP 403/access-denied source status.
-- Rebuild only this Unit 06 status table; preserve all existing source status rows.
CREATE TABLE market_source_status_new (
  source_id TEXT PRIMARY KEY,
  status TEXT NOT NULL CHECK (status IN
    ('ok','degraded','offline','rate_limited','geo_blocked','access_denied',
     'credentials_missing','needs_adapter','unknown')),
  last_success_at TEXT,
  last_error_at TEXT,
  last_error TEXT,
  checked_at TEXT NOT NULL,
  details_json TEXT
);

INSERT INTO market_source_status_new
  (source_id,status,last_success_at,last_error_at,last_error,checked_at,details_json)
SELECT source_id,status,last_success_at,last_error_at,last_error,checked_at,details_json
FROM market_source_status;

DROP TABLE market_source_status;
ALTER TABLE market_source_status_new RENAME TO market_source_status;
