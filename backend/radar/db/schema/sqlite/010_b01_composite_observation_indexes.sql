-- B01 additive composite indexes for common market/source/time lookups.
-- Existing indexes and unique constraints remain unchanged.
CREATE INDEX IF NOT EXISTS idx_orderbook_obs_market_source_time
  ON orderbook_observations(market_id, source_id, as_of);
CREATE INDEX IF NOT EXISTS idx_funding_obs_market_source_time
  ON funding_observations(market_id, source_id, as_of);
CREATE INDEX IF NOT EXISTS idx_oi_obs_market_source_time
  ON open_interest_observations(market_id, source_id, as_of);
CREATE INDEX IF NOT EXISTS idx_ls_obs_market_source_time
  ON long_short_observations(market_id, source_id, as_of);
CREATE INDEX IF NOT EXISTS idx_leverage_obs_market_source_time
  ON leverage_observations(market_id, source_id, as_of);
-- provider_event_id is the actual provider identity column in migration 007.
CREATE INDEX IF NOT EXISTS idx_liquidation_events_source_identity
  ON liquidation_events(market_id, source_id, provider_event_id);
