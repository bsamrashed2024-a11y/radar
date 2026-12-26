-- B01 additive derivative semantics: distinguish settled/predicted funding
-- without reclassifying legacy rows, and persist leverage provenance.
ALTER TABLE funding_observations
  ADD COLUMN rate_kind TEXT NOT NULL DEFAULT 'UNCLASSIFIED'
  CHECK (rate_kind IN ('SETTLED','PREDICTED','UNCLASSIFIED'));

CREATE TABLE leverage_observations (
  observation_id TEXT PRIMARY KEY,
  market_id TEXT NOT NULL REFERENCES markets(id),
  source_id TEXT NOT NULL REFERENCES data_sources(id),
  connection_epoch TEXT NOT NULL,
  sequence_id TEXT NOT NULL,
  source_ts TEXT,
  received_at TEXT NOT NULL,
  as_of TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('VENUE_REPORTED','COMPUTED','UNAVAILABLE')),
  value_decimal TEXT,
  input_source_ids_json TEXT NOT NULL DEFAULT '[]',
  formula_id TEXT,
  formula_version TEXT,
  reason_code TEXT,
  freshness_policy_id TEXT,
  freshness_evidence_json TEXT NOT NULL DEFAULT '[]',
  exchange_profile_version TEXT NOT NULL,
  contract_version TEXT NOT NULL,
  origin TEXT NOT NULL CHECK (origin IN ('LIVE','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED')),
  data_state TEXT NOT NULL CHECK (data_state IN ('LIVE','DELAYED','PARTIAL','MOCK','TEST_FIXTURE','ADAPTER_REQUIRED','UNAVAILABLE')),
  CHECK (
    (status='VENUE_REPORTED' AND value_decimal IS NOT NULL
      AND formula_id IS NULL AND formula_version IS NULL)
    OR
    (status='COMPUTED' AND value_decimal IS NOT NULL
      AND formula_id IS NOT NULL AND formula_version IS NOT NULL
      AND freshness_policy_id IS NOT NULL AND freshness_evidence_json <> '[]')
    OR
    (status='UNAVAILABLE' AND value_decimal IS NULL AND reason_code IS NOT NULL)
  ),
  UNIQUE(market_id, source_id, connection_epoch, sequence_id)
);
CREATE INDEX idx_leverage_obs_market_time
  ON leverage_observations(market_id, as_of);
