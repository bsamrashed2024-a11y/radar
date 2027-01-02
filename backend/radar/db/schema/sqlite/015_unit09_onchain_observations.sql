-- Unit 09: additive canonical on-chain observation persistence.
-- Migration 015 follows reserved alert migration 014; legacy whale tables are untouched.
CREATE TABLE onchain_observations (
  observation_id TEXT PRIMARY KEY,
  idempotency_key TEXT NOT NULL UNIQUE,
  chain_id TEXT NOT NULL,
  block_height INTEGER NOT NULL CHECK (block_height >= 0),
  block_hash TEXT NOT NULL,
  transaction_hash TEXT NOT NULL,
  transaction_index INTEGER NOT NULL CHECK (transaction_index >= 0),
  event_index INTEGER NOT NULL CHECK (event_index >= 0),
  asset_id TEXT NOT NULL,
  token_standard TEXT NOT NULL,
  token_decimals INTEGER NOT NULL CHECK (token_decimals BETWEEN 0 AND 36),
  raw_amount TEXT NOT NULL,
  normalized_amount TEXT NOT NULL,
  sender_address TEXT,
  recipient_address TEXT,
  event_type TEXT NOT NULL,
  block_time TEXT NOT NULL,
  first_seen_at TEXT NOT NULL,
  received_at TEXT NOT NULL,
  ingested_at TEXT NOT NULL,
  evaluated_at TEXT NOT NULL,
  source_id TEXT NOT NULL,
  adapter_version TEXT NOT NULL,
  source_reference TEXT NOT NULL,
  payload_sha256 TEXT NOT NULL,
  finality TEXT NOT NULL CHECK (finality IN ('UNKNOWN','PROVISIONAL','CONFIRMED','FINALIZED','ORPHANED')),
  data_state TEXT NOT NULL CHECK (data_state IN ('MOCK','TEST_FIXTURE','ADAPTER_REQUIRED','LIVE','DELAYED','PARTIAL','UNAVAILABLE','ERROR','STALE')),
  origin TEXT NOT NULL,
  completeness TEXT NOT NULL CHECK (completeness IN ('COMPLETE','PARTIAL','UNKNOWN')),
  freshness TEXT NOT NULL CHECK (freshness IN ('FRESH','STALE','UNKNOWN')),
  limitations_json TEXT NOT NULL,
  canonical_payload_json TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE INDEX idx_onchain_chain_block ON onchain_observations(chain_id, block_height, transaction_index, event_index);
CREATE INDEX idx_onchain_asset_time ON onchain_observations(asset_id, block_time);
CREATE INDEX idx_onchain_asof ON onchain_observations(first_seen_at, ingested_at);
