-- M-01: explicit, fail-closed provenance for persisted external quotes.
-- Existing observations are not retroactively declared LIVE.
ALTER TABLE external_quotes
  ADD COLUMN origin TEXT NOT NULL DEFAULT 'ADAPTER_REQUIRED'
  CHECK (origin IN ('LIVE','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED'));
