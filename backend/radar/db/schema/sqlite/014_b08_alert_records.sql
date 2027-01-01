-- Unit 23: durable, idempotent alert decisions; delivery is deliberately not implemented.
CREATE TABLE alert_records (
  idempotency_key TEXT PRIMARY KEY,
  alert_type TEXT NOT NULL,
  instrument_id TEXT NOT NULL,
  rule_id TEXT NOT NULL,
  rule_version TEXT NOT NULL,
  event_window_id TEXT NOT NULL,
  state TEXT NOT NULL CHECK (state IN ('CREATED','SUPPRESSED')),
  reasons_json TEXT NOT NULL,
  evidence_ids_json TEXT NOT NULL,
  source_ids_json TEXT NOT NULL,
  candidate_snapshot_json TEXT NOT NULL,
  observed_at TEXT NOT NULL,
  received_at TEXT NOT NULL,
  created_at TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  delivery_status TEXT NOT NULL DEFAULT 'NOT_ATTEMPTED'
    CHECK (delivery_status = 'NOT_ATTEMPTED')
);
CREATE INDEX idx_alert_records_expiry ON alert_records(state,expires_at);
CREATE INDEX idx_alert_records_instrument ON alert_records(instrument_id,created_at);
