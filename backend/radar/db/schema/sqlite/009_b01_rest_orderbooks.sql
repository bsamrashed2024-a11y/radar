-- B01 REST-only order-book observations.
-- These are point-in-time snapshots, not sequence-synchronized books.
CREATE TABLE orderbook_rest_observations (
  observation_id TEXT PRIMARY KEY,
  market_id TEXT NOT NULL REFERENCES markets(id),
  source_id TEXT NOT NULL REFERENCES data_sources(id),
  connection_epoch TEXT NOT NULL,
  provider_snapshot_ref TEXT,
  source_ts TEXT,
  received_at TEXT NOT NULL,
  as_of TEXT NOT NULL,
  depth_limit INTEGER NOT NULL CHECK (depth_limit > 0),
  connection_health TEXT NOT NULL CHECK (
    connection_health IN ('CONNECTED','DEGRADED','DISCONNECTED','RATE_LIMITED','ACCESS_DENIED','GEO_BLOCKED')
  ),
  integrity_status TEXT NOT NULL CHECK (integrity_status IN ('UNVERIFIED','STALE')),
  checksum_status TEXT NOT NULL CHECK (checksum_status IN ('UNSUPPORTED','UNVERIFIED')),
  exchange_profile_version TEXT NOT NULL,
  contract_version TEXT NOT NULL,
  top_bid_price TEXT NOT NULL,
  top_bid_quantity TEXT NOT NULL,
  top_ask_price TEXT NOT NULL,
  top_ask_quantity TEXT NOT NULL,
  origin TEXT NOT NULL CHECK (origin IN ('LIVE','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED')),
  data_state TEXT NOT NULL CHECK (
    data_state IN ('LIVE','DELAYED','PARTIAL','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED','UNAVAILABLE')
  )
);

CREATE TABLE orderbook_rest_observation_levels (
  observation_id TEXT NOT NULL REFERENCES orderbook_rest_observations(observation_id),
  side TEXT NOT NULL CHECK (side IN ('BID','ASK')),
  level_index INTEGER NOT NULL CHECK (level_index >= 0),
  price_decimal TEXT NOT NULL,
  quantity_decimal TEXT NOT NULL,
  PRIMARY KEY (observation_id, side, level_index)
);

CREATE INDEX idx_orderbook_rest_market_time
  ON orderbook_rest_observations(market_id, as_of);
CREATE INDEX idx_orderbook_rest_source_time
  ON orderbook_rest_observations(source_id, as_of);
