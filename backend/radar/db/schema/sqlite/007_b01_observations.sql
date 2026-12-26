-- B01: additive provenance-complete observations. Legacy tables and keys stay untouched.
-- No legacy row is backfilled with invented provenance.
CREATE TABLE orderbook_observations (
  observation_id TEXT PRIMARY KEY,
  market_id TEXT NOT NULL REFERENCES markets(id),
  source_id TEXT NOT NULL REFERENCES data_sources(id),
  connection_epoch TEXT NOT NULL,
  sequence_id TEXT NOT NULL,
  observation_kind TEXT NOT NULL CHECK (observation_kind IN ('SNAPSHOT','DIFF')),
  source_ts TEXT,
  received_at TEXT NOT NULL,
  as_of TEXT NOT NULL,
  connection_health TEXT NOT NULL CHECK (connection_health IN ('CONNECTED','DEGRADED','DISCONNECTED','RATE_LIMITED','ACCESS_DENIED','GEO_BLOCKED')),
  integrity_status TEXT NOT NULL CHECK (integrity_status IN ('SYNCING','SYNCED','GAP_DETECTED','STALE','LEGACY_UNVERIFIED','UNVERIFIED')),
  checksum_status TEXT NOT NULL CHECK (checksum_status IN ('VERIFIED','MISMATCH','UNSUPPORTED','UNVERIFIED')),
  origin TEXT NOT NULL CHECK (origin IN ('LIVE','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED')),
  data_state TEXT NOT NULL CHECK (data_state IN ('LIVE','DELAYED','PARTIAL','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED','UNAVAILABLE')),
  exchange_profile_version TEXT NOT NULL,
  contract_version TEXT NOT NULL,
  top_bid_price TEXT,
  top_bid_quantity TEXT,
  top_ask_price TEXT,
  top_ask_quantity TEXT,
  bid_depth TEXT,
  ask_depth TEXT,
  imbalance TEXT,
  spread_pct TEXT,
  UNIQUE(market_id, source_id, connection_epoch, sequence_id)
);
CREATE INDEX idx_orderbook_obs_market_time ON orderbook_observations(market_id, as_of);
CREATE INDEX idx_orderbook_obs_source_state ON orderbook_observations(source_id, integrity_status, as_of);

CREATE TABLE orderbook_observation_levels (
  observation_id TEXT NOT NULL REFERENCES orderbook_observations(observation_id) ON DELETE CASCADE,
  side TEXT NOT NULL CHECK (side IN ('BID','ASK')),
  level_index INTEGER NOT NULL CHECK (level_index >= 0),
  price_decimal TEXT NOT NULL,
  quantity_decimal TEXT NOT NULL,
  PRIMARY KEY(observation_id, side, level_index),
  UNIQUE(observation_id, side, price_decimal)
);

CREATE TABLE orderbook_stream_state (
  market_id TEXT NOT NULL REFERENCES markets(id),
  source_id TEXT NOT NULL REFERENCES data_sources(id),
  metric_id TEXT NOT NULL DEFAULT 'orderbook',
  connection_epoch TEXT,
  connection_health TEXT NOT NULL CHECK (connection_health IN ('CONNECTED','DEGRADED','DISCONNECTED','RATE_LIMITED','ACCESS_DENIED','GEO_BLOCKED')),
  integrity_status TEXT NOT NULL CHECK (integrity_status IN ('SYNCING','SYNCED','GAP_DETECTED','STALE','LEGACY_UNVERIFIED','UNVERIFIED')),
  last_sequence_id TEXT,
  last_source_ts TEXT,
  reason_code TEXT,
  updated_at TEXT NOT NULL,
  PRIMARY KEY(market_id, source_id, metric_id)
);

CREATE TABLE funding_observations (
  observation_id TEXT PRIMARY KEY,
  market_id TEXT NOT NULL REFERENCES markets(id),
  source_id TEXT NOT NULL REFERENCES data_sources(id),
  connection_epoch TEXT NOT NULL,
  sequence_id TEXT NOT NULL,
  source_ts TEXT,
  received_at TEXT NOT NULL,
  as_of TEXT NOT NULL,
  funding_rate_decimal TEXT NOT NULL,
  funding_interval_seconds INTEGER CHECK (funding_interval_seconds IS NULL OR funding_interval_seconds > 0),
  next_funding_ts TEXT,
  funding_convention TEXT,
  exchange_profile_version TEXT NOT NULL,
  contract_version TEXT NOT NULL,
  origin TEXT NOT NULL CHECK (origin IN ('LIVE','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED')),
  data_state TEXT NOT NULL CHECK (data_state IN ('LIVE','DELAYED','PARTIAL','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED','UNAVAILABLE')),
  UNIQUE(market_id, source_id, connection_epoch, sequence_id)
);
CREATE INDEX idx_funding_obs_market_time ON funding_observations(market_id, as_of);

CREATE TABLE open_interest_observations (
  observation_id TEXT PRIMARY KEY,
  market_id TEXT NOT NULL REFERENCES markets(id),
  source_id TEXT NOT NULL REFERENCES data_sources(id),
  connection_epoch TEXT NOT NULL,
  sequence_id TEXT NOT NULL,
  source_ts TEXT,
  received_at TEXT NOT NULL,
  as_of TEXT NOT NULL,
  raw_value_decimal TEXT NOT NULL,
  raw_unit TEXT NOT NULL CHECK (raw_unit IN ('CONTRACTS','BASE_ASSET','QUOTE_ASSET','USD','OTHER')),
  provider_notional_decimal TEXT,
  notional_currency TEXT,
  contract_size_decimal TEXT,
  contract_multiplier_decimal TEXT,
  settlement_currency TEXT,
  contract_type TEXT,
  comparability_key TEXT,
  exchange_profile_version TEXT NOT NULL,
  contract_version TEXT NOT NULL,
  origin TEXT NOT NULL CHECK (origin IN ('LIVE','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED')),
  data_state TEXT NOT NULL CHECK (data_state IN ('LIVE','DELAYED','PARTIAL','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED','UNAVAILABLE')),
  UNIQUE(market_id, source_id, connection_epoch, sequence_id)
);
CREATE INDEX idx_oi_obs_market_time ON open_interest_observations(market_id, as_of);

CREATE TABLE long_short_observations (
  observation_id TEXT PRIMARY KEY,
  market_id TEXT NOT NULL REFERENCES markets(id),
  source_id TEXT NOT NULL REFERENCES data_sources(id),
  connection_epoch TEXT NOT NULL,
  sequence_id TEXT NOT NULL,
  source_ts TEXT,
  received_at TEXT NOT NULL,
  as_of TEXT NOT NULL,
  long_pct_decimal TEXT,
  short_pct_decimal TEXT,
  ratio_decimal TEXT,
  population_definition TEXT NOT NULL,
  time_window_seconds INTEGER CHECK (time_window_seconds IS NULL OR time_window_seconds > 0),
  comparability_key TEXT,
  exchange_profile_version TEXT NOT NULL,
  contract_version TEXT NOT NULL,
  origin TEXT NOT NULL CHECK (origin IN ('LIVE','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED')),
  data_state TEXT NOT NULL CHECK (data_state IN ('LIVE','DELAYED','PARTIAL','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED','UNAVAILABLE')),
  UNIQUE(market_id, source_id, connection_epoch, sequence_id)
);
CREATE INDEX idx_ls_obs_market_time ON long_short_observations(market_id, as_of);

CREATE TABLE liquidation_events (
  event_id TEXT PRIMARY KEY,
  market_id TEXT NOT NULL REFERENCES markets(id),
  source_id TEXT NOT NULL REFERENCES data_sources(id),
  connection_epoch TEXT NOT NULL,
  provider_event_id TEXT,
  dedupe_key TEXT NOT NULL,
  source_event_ts TEXT NOT NULL,
  received_at TEXT NOT NULL,
  side TEXT NOT NULL CHECK (side IN ('LONG','SHORT')),
  amount_decimal TEXT NOT NULL,
  amount_unit TEXT NOT NULL CHECK (amount_unit IN ('USD','CONTRACTS','BASE_ASSET','QUOTE_ASSET','OTHER')),
  price_decimal TEXT,
  dedupe_method_version TEXT NOT NULL,
  exchange_profile_version TEXT NOT NULL,
  contract_version TEXT NOT NULL,
  integrity_status TEXT NOT NULL CHECK (integrity_status IN ('SYNCING','SYNCED','GAP_DETECTED','STALE','LEGACY_UNVERIFIED','UNVERIFIED')),
  origin TEXT NOT NULL CHECK (origin IN ('LIVE','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED')),
  data_state TEXT NOT NULL CHECK (data_state IN ('LIVE','DELAYED','PARTIAL','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED','UNAVAILABLE')),
  UNIQUE(source_id, dedupe_key),
  UNIQUE(source_id, market_id, provider_event_id)
);
CREATE INDEX idx_liquidation_events_market_time ON liquidation_events(market_id, source_event_ts);

CREATE TABLE capability_evidence (
  evidence_id TEXT PRIMARY KEY,
  exchange_id TEXT NOT NULL REFERENCES exchanges(id),
  capability TEXT NOT NULL,
  market_type TEXT NOT NULL,
  exchange_profile_version TEXT NOT NULL,
  tested_sha TEXT NOT NULL,
  tested_at TEXT NOT NULL,
  evidence_state TEXT NOT NULL CHECK (evidence_state IN ('SUPPORTED','PARTIAL','UNSUPPORTED','UNTESTED','GEO_BLOCKED','ERROR')),
  evidence_json TEXT NOT NULL,
  UNIQUE(exchange_id, capability, market_type, exchange_profile_version, tested_sha)
);
CREATE INDEX idx_capability_evidence_lookup ON capability_evidence(exchange_id, capability, market_type, tested_at);
