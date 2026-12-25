-- Unit 06: external market vision data layer. Additive; legacy schema remains untouched.
CREATE TABLE external_markets (
  id TEXT PRIMARY KEY,
  market_type TEXT NOT NULL CHECK (market_type IN ('crypto','metals','energy','forex','equities','macro')),
  name TEXT NOT NULL,
  description TEXT,
  enabled INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0,1)),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  UNIQUE(market_type, name)
);

CREATE TABLE external_instruments (
  id TEXT PRIMARY KEY,
  market_id TEXT NOT NULL REFERENCES external_markets(id),
  symbol TEXT NOT NULL,
  name TEXT NOT NULL,
  instrument_type TEXT NOT NULL CHECK (instrument_type IN
    ('spot','future','index','yield','macro','production','inventory','consumption','equity','fx_pair')),
  price_type TEXT NOT NULL CHECK (price_type IN
    ('price','index_level','yield_percent','macro_value','volume')),
  quote_currency TEXT,
  unit TEXT,
  trading_hours TEXT,
  expected_delay_seconds INTEGER CHECK (expected_delay_seconds IS NULL OR expected_delay_seconds >= 0),
  coverage_status TEXT NOT NULL DEFAULT 'ADAPTER_REQUIRED'
    CHECK (coverage_status IN ('AVAILABLE','PARTIAL','ADAPTER_REQUIRED','DISABLED')),
  reliability REAL CHECK (reliability IS NULL OR reliability BETWEEN 0 AND 1),
  source_reference TEXT,
  is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0,1)),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  UNIQUE(market_id, symbol, instrument_type)
);
CREATE INDEX idx_external_instruments_market ON external_instruments(market_id, is_active);

CREATE TABLE external_symbol_mappings (
  id TEXT PRIMARY KEY,
  instrument_id TEXT NOT NULL REFERENCES external_instruments(id) ON DELETE CASCADE,
  source_id TEXT NOT NULL,
  source_symbol TEXT NOT NULL,
  mapping_notes TEXT,
  is_primary INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0,1)),
  created_at TEXT NOT NULL,
  UNIQUE(instrument_id, source_id),
  UNIQUE(source_id, source_symbol)
);
CREATE INDEX idx_external_symbol_mapping_instrument ON external_symbol_mappings(instrument_id);

CREATE TABLE external_ohlcv (
  instrument_id TEXT NOT NULL REFERENCES external_instruments(id),
  source_id TEXT NOT NULL,
  timeframe TEXT NOT NULL,
  source_ts TEXT NOT NULL,
  received_at TEXT NOT NULL,
  open REAL NOT NULL CHECK (open > 0),
  high REAL NOT NULL CHECK (high > 0),
  low REAL NOT NULL CHECK (low > 0),
  close REAL NOT NULL CHECK (close > 0),
  volume REAL CHECK (volume IS NULL OR volume >= 0),
  data_age_seconds REAL CHECK (data_age_seconds IS NULL OR data_age_seconds >= 0),
  fetch_latency_ms REAL CHECK (fetch_latency_ms IS NULL OR fetch_latency_ms >= 0),
  is_realtime INTEGER NOT NULL DEFAULT 0 CHECK (is_realtime IN (0,1)),
  is_revised INTEGER NOT NULL DEFAULT 0 CHECK (is_revised IN (0,1)),
  is_derived INTEGER NOT NULL DEFAULT 0 CHECK (is_derived IN (0,1)),
  clock_skew_suspected INTEGER NOT NULL DEFAULT 0 CHECK (clock_skew_suspected IN (0,1)),
  source_reliability REAL CHECK (source_reliability IS NULL OR source_reliability BETWEEN 0 AND 1),
  conflicting_sources TEXT,
  PRIMARY KEY(instrument_id, source_id, timeframe, source_ts),
  CHECK (high >= low AND high >= open AND high >= close),
  CHECK (low <= open AND low <= close)
);
CREATE INDEX idx_external_ohlcv_received ON external_ohlcv(received_at);
CREATE INDEX idx_external_ohlcv_source_ts ON external_ohlcv(instrument_id, source_ts);

CREATE TABLE external_quotes (
  id TEXT PRIMARY KEY,
  instrument_id TEXT NOT NULL REFERENCES external_instruments(id),
  source_id TEXT NOT NULL,
  source_ts TEXT NOT NULL,
  received_at TEXT NOT NULL,
  price REAL NOT NULL CHECK (price > 0),
  bid REAL CHECK (bid IS NULL OR bid >= 0),
  ask REAL CHECK (ask IS NULL OR ask >= 0),
  volume REAL CHECK (volume IS NULL OR volume >= 0),
  data_age_seconds REAL CHECK (data_age_seconds IS NULL OR data_age_seconds >= 0),
  fetch_latency_ms REAL CHECK (fetch_latency_ms IS NULL OR fetch_latency_ms >= 0),
  is_realtime INTEGER NOT NULL DEFAULT 0 CHECK (is_realtime IN (0,1)),
  is_revised INTEGER NOT NULL DEFAULT 0 CHECK (is_revised IN (0,1)),
  is_derived INTEGER NOT NULL DEFAULT 0 CHECK (is_derived IN (0,1)),
  clock_skew_suspected INTEGER NOT NULL DEFAULT 0 CHECK (clock_skew_suspected IN (0,1)),
  source_reliability REAL CHECK (source_reliability IS NULL OR source_reliability BETWEEN 0 AND 1),
  conflicting_sources TEXT,
  UNIQUE(instrument_id, source_id, source_ts)
);
CREATE INDEX idx_external_quotes_received ON external_quotes(received_at);
CREATE INDEX idx_external_quotes_instrument ON external_quotes(instrument_id, source_ts);

CREATE TABLE macro_data (
  id TEXT PRIMARY KEY,
  instrument_id TEXT NOT NULL REFERENCES external_instruments(id),
  source_id TEXT NOT NULL,
  data_category TEXT NOT NULL CHECK (data_category IN
    ('economic','production','inventory','consumption','other')),
  observation_date TEXT NOT NULL,
  value REAL NOT NULL,
  unit TEXT,
  source_ts TEXT,
  received_at TEXT NOT NULL,
  realtime_start TEXT,
  realtime_end TEXT,
  is_realtime INTEGER NOT NULL DEFAULT 0 CHECK (is_realtime IN (0,1)),
  is_revised INTEGER DEFAULT NULL CHECK (is_revised IS NULL OR is_revised IN (0,1)),
  is_derived INTEGER NOT NULL DEFAULT 0 CHECK (is_derived IN (0,1)),
  conflicting_sources TEXT,
  clock_skew_suspected INTEGER NOT NULL DEFAULT 0 CHECK (clock_skew_suspected IN (0,1)),
  source_reliability REAL CHECK (source_reliability IS NULL OR source_reliability BETWEEN 0 AND 1),
  notes TEXT,
  UNIQUE(instrument_id, source_id, observation_date, realtime_start)
);
CREATE INDEX idx_macro_data_observation ON macro_data(instrument_id, observation_date);
CREATE INDEX idx_macro_data_vintage ON macro_data(instrument_id, realtime_start, realtime_end);

CREATE TABLE market_source_status (
  source_id TEXT PRIMARY KEY,
  status TEXT NOT NULL CHECK (status IN
    ('ok','degraded','offline','rate_limited','geo_blocked','credentials_missing','needs_adapter','unknown')),
  last_success_at TEXT,
  last_error_at TEXT,
  last_error TEXT,
  checked_at TEXT NOT NULL,
  details_json TEXT
);

CREATE TABLE market_ingestion_log (
  id TEXT PRIMARY KEY,
  source_id TEXT NOT NULL,
  instrument_id TEXT REFERENCES external_instruments(id),
  operation TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('success','partial','failed','skipped')),
  started_at TEXT NOT NULL,
  finished_at TEXT,
  records_received INTEGER NOT NULL DEFAULT 0 CHECK (records_received >= 0),
  records_written INTEGER NOT NULL DEFAULT 0 CHECK (records_written >= 0),
  error_code TEXT,
  error_message TEXT,
  details_json TEXT
);
CREATE INDEX idx_market_ingestion_source_time ON market_ingestion_log(source_id, started_at);

CREATE TABLE market_instrument_source_metrics (
  source_id TEXT NOT NULL,
  instrument_id TEXT NOT NULL REFERENCES external_instruments(id),
  avg_data_age_seconds REAL CHECK (avg_data_age_seconds IS NULL OR avg_data_age_seconds >= 0),
  avg_fetch_latency_ms REAL CHECK (avg_fetch_latency_ms IS NULL OR avg_fetch_latency_ms >= 0),
  sample_count INTEGER NOT NULL DEFAULT 0 CHECK (sample_count >= 0),
  last_sample_at TEXT,
  updated_at TEXT NOT NULL,
  PRIMARY KEY(source_id, instrument_id)
);
