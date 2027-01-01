-- Unit 09: append-only finality/reorg evidence; base observations remain immutable.
CREATE TABLE onchain_finality_events (
  event_id TEXT PRIMARY KEY,
  idempotency_key TEXT NOT NULL UNIQUE,
  observation_id TEXT NOT NULL REFERENCES onchain_observations(observation_id),
  previous_finality TEXT NOT NULL CHECK (previous_finality IN ('UNKNOWN','PROVISIONAL','CONFIRMED','FINALIZED','ORPHANED')),
  new_finality TEXT NOT NULL CHECK (new_finality IN ('PROVISIONAL','CONFIRMED','FINALIZED','ORPHANED')),
  block_hash TEXT NOT NULL,
  canonical_block_hash TEXT NOT NULL,
  observed_at TEXT NOT NULL,
  source_id TEXT NOT NULL,
  source_reference TEXT NOT NULL,
  evidence_sha256 TEXT NOT NULL,
  reason TEXT NOT NULL,
  canonical_payload_json TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE INDEX idx_onchain_finality_observation_time
  ON onchain_finality_events(observation_id, observed_at, created_at);
