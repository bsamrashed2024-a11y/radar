-- ============================================================
-- 001_init.sql — 49 جدولًا (46 أساسي + 3 ملخصات)
-- SQLite dialect. قابل للنقل إلى PostgreSQL عبر schema/postgres/.
-- ============================================================

-- ── أ) التأسيس (3) ─────────────────────────────────────────
CREATE TABLE data_sources (
  id           TEXT PRIMARY KEY,
  name         TEXT NOT NULL UNIQUE,
  kind         TEXT NOT NULL,
  base_url     TEXT,
  reliability  REAL CHECK (reliability BETWEEN 0 AND 1),
  rate_limit_json TEXT,
  notes        TEXT
);

CREATE TABLE exchanges (
  id             TEXT PRIMARY KEY,
  ccxt_id        TEXT UNIQUE,
  display_name   TEXT NOT NULL,
  has_ws_public  INTEGER CHECK (has_ws_public IN (0,1)),
  has_derivatives INTEGER CHECK (has_derivatives IN (0,1)),
  notes          TEXT,
  created_at     TEXT NOT NULL
);

-- (schema_version تُنشأ في migrations.py قبل أي ترحيل)

-- ── ب) العملات والأسواق (5) ─────────────────────────────────
CREATE TABLE coins (
  id                  TEXT PRIMARY KEY,
  symbol              TEXT NOT NULL,
  name                TEXT,
  slug                TEXT UNIQUE,
  is_wrapped          INTEGER NOT NULL DEFAULT 0 CHECK (is_wrapped IN (0,1)),
  wrapped_of_coin_id  TEXT REFERENCES coins(id),
  categories_json     TEXT,
  created_at          TEXT NOT NULL,
  updated_at          TEXT NOT NULL
);
CREATE INDEX idx_coins_symbol ON coins(symbol);

CREATE TABLE coin_identifiers (
  id              TEXT PRIMARY KEY,
  coin_id         TEXT NOT NULL REFERENCES coins(id),
  source          TEXT NOT NULL,
  platform        TEXT NOT NULL DEFAULT '',
  external_id     TEXT NOT NULL,
  network         TEXT NOT NULL DEFAULT '',
  contract_addr   TEXT,
  is_primary      INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0,1)),
  created_at      TEXT NOT NULL,
  UNIQUE(source, external_id, platform, network)
);
CREATE INDEX idx_ci_coin ON coin_identifiers(coin_id);

CREATE TABLE markets (
  id                TEXT PRIMARY KEY,
  exchange_id       TEXT NOT NULL REFERENCES exchanges(id),
  base_coin_id      TEXT NOT NULL REFERENCES coins(id),
  quote_coin_id     TEXT NOT NULL REFERENCES coins(id),
  symbol            TEXT NOT NULL,
  market_type       TEXT NOT NULL,
  settle_coin_id    TEXT REFERENCES coins(id),
  expiry_utc        TEXT,
  contract_type     TEXT,
  is_linear         INTEGER CHECK (is_linear IN (0,1)),
  is_inverse        INTEGER CHECK (is_inverse IN (0,1)),
  active            INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0,1)),
  created_at        TEXT NOT NULL,
  UNIQUE(exchange_id, base_coin_id, quote_coin_id, market_type, symbol)
);
CREATE INDEX idx_markets_exchange ON markets(exchange_id);
CREATE INDEX idx_markets_base     ON markets(base_coin_id);

CREATE TABLE market_pairs (
  id              TEXT PRIMARY KEY,
  base_coin_id    TEXT NOT NULL REFERENCES coins(id),
  quote_coin_id   TEXT NOT NULL REFERENCES coins(id),
  canonical_name  TEXT NOT NULL,
  created_at      TEXT NOT NULL,
  UNIQUE(base_coin_id, quote_coin_id)
);

CREATE TABLE market_pair_links (
  pair_id     TEXT NOT NULL REFERENCES market_pairs(id),
  market_id   TEXT NOT NULL REFERENCES markets(id),
  PRIMARY KEY(pair_id, market_id)
);

-- ── ج) الأسعار (3) ──────────────────────────────────────────
CREATE TABLE tickers (
  market_id       TEXT NOT NULL REFERENCES markets(id),
  ts_utc          TEXT NOT NULL,
  bid REAL, ask REAL, last REAL,
  volume_24h      REAL,
  change_24h_pct  REAL,
  PRIMARY KEY(market_id, ts_utc)
);

CREATE TABLE ohlcv (
  market_id   TEXT NOT NULL REFERENCES markets(id),
  timeframe   TEXT NOT NULL,
  ts_utc      TEXT NOT NULL,
  open REAL NOT NULL CHECK (open > 0),
  high REAL NOT NULL CHECK (high > 0),
  low  REAL NOT NULL CHECK (low  > 0),
  close REAL NOT NULL CHECK (close > 0),
  volume REAL NOT NULL CHECK (volume >= 0),
  source TEXT,
  CHECK (high >= low),
  CHECK (high >= open),
  CHECK (high >= close),
  CHECK (low  <= open),
  CHECK (low  <= close),
  PRIMARY KEY(market_id, timeframe, ts_utc)
);
CREATE INDEX idx_ohlcv_ts ON ohlcv(ts_utc);

CREATE TABLE trades (
  id TEXT PRIMARY KEY,
  market_id TEXT NOT NULL REFERENCES markets(id),
  ts_utc TEXT NOT NULL,
  price REAL NOT NULL CHECK (price > 0),
  size REAL NOT NULL CHECK (size > 0),
  side TEXT CHECK (side IN ('buy','sell')),
  source TEXT
);
CREATE INDEX idx_trades_ts ON trades(ts_utc);

-- ── د) السيولة (2) ──────────────────────────────────────────
CREATE TABLE orderbook_snapshots (
  market_id TEXT NOT NULL REFERENCES markets(id),
  ts_utc TEXT NOT NULL,
  bid_depth REAL, ask_depth REAL,
  imbalance REAL,
  top_bid REAL, top_ask REAL,
  spread_pct REAL,
  PRIMARY KEY(market_id, ts_utc)
);

CREATE TABLE liquidity_metrics (
  id TEXT PRIMARY KEY,
  market_id TEXT NOT NULL REFERENCES markets(id),
  ts_utc TEXT NOT NULL,
  wall_bid_json TEXT, wall_ask_json TEXT,
  spoofing_score REAL CHECK (spoofing_score BETWEEN 0 AND 1),
  slippage_bps_1k REAL,
  slippage_bps_10k REAL
);

-- ── هـ) المشتقات (4) ────────────────────────────────────────
CREATE TABLE funding_rates (
  market_id TEXT NOT NULL REFERENCES markets(id),
  ts_utc TEXT NOT NULL,
  rate REAL NOT NULL,
  next_funding_ts TEXT,
  PRIMARY KEY(market_id, ts_utc)
);

CREATE TABLE open_interest (
  market_id TEXT NOT NULL REFERENCES markets(id),
  ts_utc TEXT NOT NULL,
  oi_contracts REAL,
  oi_usd REAL,
  PRIMARY KEY(market_id, ts_utc)
);

CREATE TABLE liquidations (
  id TEXT PRIMARY KEY,
  market_id TEXT NOT NULL REFERENCES markets(id),
  ts_utc TEXT NOT NULL,
  side TEXT CHECK (side IN ('long','short')),
  amount_usd REAL NOT NULL CHECK (amount_usd >= 0),
  price REAL
);

CREATE TABLE long_short (
  market_id TEXT NOT NULL REFERENCES markets(id),
  ts_utc TEXT NOT NULL,
  long_pct REAL CHECK (long_pct BETWEEN 0 AND 100),
  short_pct REAL CHECK (short_pct BETWEEN 0 AND 100),
  ratio REAL,
  PRIMARY KEY(market_id, ts_utc)
);

-- ── و) الحيتان وOn-chain (4) ────────────────────────────────
CREATE TABLE whale_transactions (
  id TEXT PRIMARY KEY,
  coin_id TEXT NOT NULL REFERENCES coins(id),
  tx_hash TEXT NOT NULL,
  ts_utc TEXT NOT NULL,
  amount REAL NOT NULL CHECK (amount >= 0),
  usd_value REAL,
  from_address TEXT, to_address TEXT,
  from_label TEXT, to_label TEXT,
  is_exchange_inflow  INTEGER CHECK (is_exchange_inflow  IN (0,1)),
  is_exchange_outflow INTEGER CHECK (is_exchange_outflow IN (0,1)),
  is_internal_transfer INTEGER CHECK (is_internal_transfer IN (0,1)),
  source TEXT,
  UNIQUE(tx_hash, coin_id)
);
CREATE INDEX idx_whale_ts ON whale_transactions(ts_utc);

CREATE TABLE wallet_clusters (
  id TEXT PRIMARY KEY,
  label TEXT,
  addresses_json TEXT NOT NULL,
  confidence REAL CHECK (confidence BETWEEN 0 AND 1),
  created_at TEXT NOT NULL
);

CREATE TABLE wallet_flows (
  id TEXT PRIMARY KEY,
  coin_id TEXT NOT NULL REFERENCES coins(id),
  ts_utc TEXT NOT NULL,
  cluster_id TEXT REFERENCES wallet_clusters(id),
  direction TEXT CHECK (direction IN ('in','out')),
  amount REAL NOT NULL CHECK (amount >= 0),
  usd_value REAL,
  notes TEXT
);

CREATE TABLE exchange_flows (
  id TEXT PRIMARY KEY,
  coin_id TEXT NOT NULL REFERENCES coins(id),
  exchange_id TEXT NOT NULL REFERENCES exchanges(id),
  ts_utc TEXT NOT NULL,
  net_flow REAL,
  gross_inflow REAL, gross_outflow REAL,
  source TEXT
);

-- ── ز) المؤشرات (2) ─────────────────────────────────────────
CREATE TABLE indicators (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  family TEXT,
  params_json TEXT,
  description TEXT
);

CREATE TABLE indicator_values (
  market_id TEXT NOT NULL REFERENCES markets(id),
  indicator_id TEXT NOT NULL REFERENCES indicators(id),
  timeframe TEXT NOT NULL,
  ts_utc TEXT NOT NULL,
  value REAL,
  PRIMARY KEY(market_id, indicator_id, timeframe, ts_utc)
);

-- ── ح) التحليل والأدلة (5) ──────────────────────────────────
CREATE TABLE strategies (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  family TEXT,
  params_json TEXT,
  description TEXT
);

CREATE TABLE analysis_runs (
  id TEXT PRIMARY KEY,
  run_type TEXT NOT NULL,
  ts_utc TEXT NOT NULL,
  market_scope_json TEXT,
  status TEXT NOT NULL,
  error TEXT,
  config_json TEXT
);

CREATE TABLE signals (
  id TEXT PRIMARY KEY,
  analysis_run_id TEXT REFERENCES analysis_runs(id),
  coin_id TEXT REFERENCES coins(id),
  market_id TEXT REFERENCES markets(id),
  strategy_id TEXT REFERENCES strategies(id),
  ts_utc TEXT NOT NULL,
  direction TEXT NOT NULL CHECK (direction IN ('long','short','neutral')),
  score REAL NOT NULL CHECK (score BETWEEN 0 AND 100),
  confidence REAL NOT NULL CHECK (confidence BETWEEN 0 AND 1),
  rationale TEXT,
  invalidation_level REAL,
  targets_json TEXT,
  evidence_ids_json TEXT
);
CREATE INDEX idx_signals_ts ON signals(ts_utc);

CREATE TABLE evidence (
  id TEXT PRIMARY KEY,
  kind TEXT NOT NULL,
  source TEXT NOT NULL,
  source_ts TEXT,
  observed_at TEXT NOT NULL,
  payload_json TEXT NOT NULL,
  quality_score REAL CHECK (quality_score BETWEEN 0 AND 1),
  checksum TEXT NOT NULL
);
CREATE INDEX idx_evidence_kind ON evidence(kind);

CREATE TABLE evidence_links (
  evidence_id TEXT NOT NULL REFERENCES evidence(id),
  target_type TEXT NOT NULL,
  target_id   TEXT NOT NULL,
  role        TEXT,
  created_at  TEXT NOT NULL,
  PRIMARY KEY(evidence_id, target_type, target_id)
);
CREATE INDEX idx_evidence_links_target ON evidence_links(target_type, target_id);

-- ── ط) الأخبار والأحداث (4) ─────────────────────────────────
CREATE TABLE news (
  id TEXT PRIMARY KEY,
  source TEXT, url TEXT UNIQUE,
  title TEXT, summary TEXT,
  published_at TEXT, received_at TEXT,
  language TEXT, category TEXT,
  affected_coins_json TEXT, affected_sectors_json TEXT,
  sentiment TEXT CHECK (sentiment IN ('positive','negative','neutral','unknown')),
  importance REAL CHECK (importance BETWEEN 0 AND 1)
);

CREATE TABLE global_events (
  id TEXT PRIMARY KEY,
  event_type TEXT,
  category   TEXT,
  title TEXT, description TEXT,
  started_at TEXT, announced_at TEXT,
  region_json TEXT,
  affected_coins_json TEXT,
  impact_score REAL CHECK (impact_score BETWEEN -1 AND 1),
  source TEXT, url TEXT UNIQUE
);

CREATE TABLE listings (
  id TEXT PRIMARY KEY,
  exchange_id TEXT REFERENCES exchanges(id),
  coin_symbol TEXT,
  coin_id TEXT REFERENCES coins(id),
  announced_at TEXT NOT NULL,
  listed_at TEXT,
  status TEXT CHECK (status IN ('announced','listed','delayed','cancelled')),
  source TEXT, url TEXT UNIQUE
);

CREATE TABLE analysis_evidence_snapshots (
  id TEXT PRIMARY KEY,
  analysis_run_id TEXT NOT NULL REFERENCES analysis_runs(id),
  created_at TEXT NOT NULL,
  evidence_count INTEGER NOT NULL CHECK (evidence_count >= 0),
  evidence_ids_json TEXT NOT NULL,
  snapshot_json TEXT NOT NULL,
  snapshot_hash TEXT NOT NULL
);

-- ── ي) ذاكرة AI (3) ─────────────────────────────────────────
CREATE TABLE conversations (
  id TEXT PRIMARY KEY,
  started_at TEXT NOT NULL,
  last_message_at TEXT,
  title TEXT,
  context_coins_json TEXT
);

CREATE TABLE messages (
  id TEXT PRIMARY KEY,
  conversation_id TEXT NOT NULL REFERENCES conversations(id),
  role TEXT NOT NULL CHECK (role IN ('user','assistant','system')),
  ts_utc TEXT NOT NULL,
  content TEXT NOT NULL,
  provider TEXT, model TEXT,
  warnings_json TEXT
);
CREATE INDEX idx_messages_ts ON messages(ts_utc);

CREATE TABLE message_evidence_refs (
  message_id TEXT NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
  evidence_id TEXT NOT NULL REFERENCES evidence(id),
  role TEXT,
  PRIMARY KEY(message_id, evidence_id)
);

-- ── ك) التنبيهات (3) ────────────────────────────────────────
CREATE TABLE alert_rules (
  id TEXT PRIMARY KEY,
  name TEXT,
  rule_type TEXT NOT NULL,
  params_json TEXT,
  min_score REAL, max_risk REAL,
  dedup_window_sec INTEGER NOT NULL DEFAULT 300 CHECK (dedup_window_sec >= 0),
  enabled INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0,1)),
  created_at TEXT NOT NULL
);

CREATE TABLE alerts (
  id TEXT PRIMARY KEY,
  rule_id TEXT REFERENCES alert_rules(id),
  coin_id TEXT REFERENCES coins(id),
  signal_id TEXT REFERENCES signals(id),
  ts_utc TEXT NOT NULL,
  alert_type TEXT NOT NULL,
  severity TEXT CHECK (severity IN ('info','warning','critical')),
  title TEXT, body TEXT,
  dedup_key TEXT
);
CREATE INDEX idx_alerts_dedup ON alerts(dedup_key, ts_utc);

CREATE TABLE alert_history (
  id TEXT PRIMARY KEY,
  alert_id TEXT NOT NULL REFERENCES alerts(id),
  ts_utc TEXT NOT NULL,
  channel TEXT,
  status TEXT,
  error TEXT
);

-- ── ل) جودة البيانات (3) ────────────────────────────────────
CREATE TABLE source_status (
  source_id TEXT PRIMARY KEY,
  last_success_at TEXT, last_error_at TEXT, last_error TEXT,
  status TEXT,
  latency_ms INTEGER,
  updated_at TEXT NOT NULL
);

CREATE TABLE data_quality (
  id TEXT PRIMARY KEY,
  source_id TEXT NOT NULL,
  ts_utc TEXT NOT NULL,
  metric TEXT NOT NULL,
  value REAL,
  notes TEXT
);

CREATE TABLE data_gaps (
  id TEXT PRIMARY KEY,
  source_id TEXT NOT NULL,
  market_id TEXT,
  timeframe TEXT,
  gap_start_ts TEXT, gap_end_ts TEXT,
  detected_at TEXT
);

-- ── م) الذاكرة والتقييم (3) ─────────────────────────────────
CREATE TABLE signal_outcomes (
  signal_id TEXT PRIMARY KEY REFERENCES signals(id),
  evaluated_at TEXT NOT NULL,
  outcome TEXT NOT NULL CHECK (outcome IN ('success','fail','neutral','pending')),
  realized_pct REAL,
  hit_target TEXT,
  hit_invalidation INTEGER DEFAULT 0 CHECK (hit_invalidation IN (0,1)),
  notes TEXT
);

CREATE TABLE prediction_history (
  id TEXT PRIMARY KEY,
  analysis_run_id TEXT,
  coin_id TEXT,
  ts_utc TEXT NOT NULL,
  predicted_direction TEXT,
  confidence REAL CHECK (confidence BETWEEN 0 AND 1),
  actual_direction TEXT,
  actual_pct REAL,
  resolved_at TEXT
);

CREATE TABLE backtest_runs (
  id TEXT PRIMARY KEY,
  strategy_id TEXT REFERENCES strategies(id),
  coin_scope_json TEXT,
  timeframe TEXT,
  from_ts TEXT, to_ts TEXT,
  metrics_json TEXT,
  started_at TEXT, finished_at TEXT
);

-- ── ن) التدقيق والتتبع (2) ──────────────────────────────────
CREATE TABLE audit_log (
  id TEXT PRIMARY KEY,
  ts_utc TEXT NOT NULL,
  actor TEXT NOT NULL,
  action TEXT NOT NULL,
  entity TEXT NOT NULL,
  entity_id TEXT,
  payload_json TEXT,
  prev_hash TEXT NOT NULL,
  row_hash  TEXT NOT NULL,
  UNIQUE(prev_hash),
  UNIQUE(row_hash)
);

CREATE TABLE system_events (
  id TEXT PRIMARY KEY,
  ts_utc TEXT NOT NULL,
  severity TEXT,
  source TEXT,
  event_type TEXT,
  message TEXT,
  payload_json TEXT
);

-- ── س) الملخصات (3) ─────────────────────────────────────────
CREATE TABLE tickers_1h_summary (
  market_id TEXT NOT NULL,
  hour_utc TEXT NOT NULL,
  open REAL, high REAL, low REAL, close REAL,
  volume REAL,
  first_ts TEXT,
  last_ts TEXT,
  PRIMARY KEY(market_id, hour_utc)
);

CREATE TABLE orderbook_1h_summary (
  market_id TEXT NOT NULL,
  hour_utc TEXT NOT NULL,
  avg_imbalance REAL,
  max_wall_size REAL,
  avg_imbalance_sum REAL NOT NULL DEFAULT 0,
  avg_imbalance_count INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY(market_id, hour_utc)
);

CREATE TABLE whale_daily_summary (
  coin_id TEXT NOT NULL,
  day_utc TEXT NOT NULL,
  inflow_usd REAL NOT NULL DEFAULT 0,
  outflow_usd REAL NOT NULL DEFAULT 0,
  net_usd REAL NOT NULL DEFAULT 0,
  tx_count INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY(coin_id, day_utc)
);
