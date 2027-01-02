-- Unit 22: append-only, provenance-aware indicator and school evidence.
-- Legacy indicator_values remains untouched and is never promoted to verified evidence.

CREATE TABLE unit10_indicator_snapshots (
    snapshot_id TEXT PRIMARY KEY,
    indicator_id TEXT NOT NULL,
    formula_id TEXT NOT NULL,
    formula_version TEXT NOT NULL,
    parameters_json TEXT NOT NULL,
    market_id TEXT NOT NULL,
    source_id TEXT NOT NULL,
    market_type TEXT NOT NULL,
    contract_id TEXT,
    quote_currency TEXT,
    timeframe TEXT NOT NULL,
    candle_id TEXT NOT NULL,
    interval_start TEXT NOT NULL,
    interval_end TEXT NOT NULL,
    source_ts TEXT NOT NULL,
    received_at TEXT NOT NULL,
    evaluated_at TEXT NOT NULL,
    status TEXT NOT NULL,
    values_json TEXT NOT NULL,
    output_unit TEXT NOT NULL,
    input_count INTEGER NOT NULL CHECK (input_count >= 0),
    input_candle_ids_json TEXT NOT NULL,
    input_provenance_json TEXT NOT NULL,
    missing_interval_state TEXT NOT NULL,
    origin TEXT NOT NULL,
    data_state TEXT NOT NULL,
    capability_status TEXT NOT NULL,
    volume_unit TEXT,
    volume_semantics TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX idx_unit10_snapshots_lookup
    ON unit10_indicator_snapshots(market_id, source_id, timeframe, indicator_id, evaluated_at DESC);
CREATE INDEX idx_unit10_snapshots_asof
    ON unit10_indicator_snapshots(evaluated_at, market_id, source_id);

CREATE TRIGGER trg_unit10_indicator_snapshots_no_update
BEFORE UPDATE ON unit10_indicator_snapshots
BEGIN
    SELECT RAISE(ABORT, 'unit10_indicator_snapshots_append_only');
END;
CREATE TRIGGER trg_unit10_indicator_snapshots_no_delete
BEFORE DELETE ON unit10_indicator_snapshots
BEGIN
    SELECT RAISE(ABORT, 'unit10_indicator_snapshots_append_only');
END;

CREATE TABLE unit11_school_findings (
    finding_id TEXT PRIMARY KEY,
    school_id TEXT NOT NULL,
    rule_version TEXT NOT NULL,
    market_id TEXT NOT NULL,
    source_id TEXT NOT NULL,
    market_type TEXT NOT NULL,
    contract_id TEXT,
    quote_currency TEXT,
    timeframe TEXT NOT NULL,
    candle_id TEXT NOT NULL,
    interval_start TEXT NOT NULL,
    interval_end TEXT NOT NULL,
    evaluated_at TEXT NOT NULL,
    status TEXT NOT NULL,
    finding TEXT NOT NULL,
    reasons_json TEXT NOT NULL,
    observed_values_json TEXT NOT NULL,
    origin TEXT NOT NULL,
    data_state TEXT NOT NULL,
    capability_status TEXT NOT NULL,
    freshness TEXT NOT NULL,
    completeness TEXT NOT NULL,
    production_eligible INTEGER NOT NULL DEFAULT 0 CHECK (production_eligible = 0),
    created_at TEXT NOT NULL
);
CREATE INDEX idx_unit11_school_findings_lookup
    ON unit11_school_findings(market_id, source_id, timeframe, school_id, evaluated_at DESC);
CREATE INDEX idx_unit11_school_findings_asof
    ON unit11_school_findings(evaluated_at, market_id, source_id);

CREATE TABLE unit11_school_finding_evidence (
    finding_id TEXT NOT NULL REFERENCES unit11_school_findings(finding_id),
    snapshot_id TEXT NOT NULL REFERENCES unit10_indicator_snapshots(snapshot_id),
    position INTEGER NOT NULL CHECK (position >= 0),
    PRIMARY KEY(finding_id, snapshot_id),
    UNIQUE(finding_id, position)
);
CREATE INDEX idx_unit11_finding_evidence_snapshot
    ON unit11_school_finding_evidence(snapshot_id);

CREATE TRIGGER trg_unit11_school_findings_no_update
BEFORE UPDATE ON unit11_school_findings
BEGIN
    SELECT RAISE(ABORT, 'unit11_school_findings_append_only');
END;
CREATE TRIGGER trg_unit11_school_findings_no_delete
BEFORE DELETE ON unit11_school_findings
BEGIN
    SELECT RAISE(ABORT, 'unit11_school_findings_append_only');
END;
CREATE TRIGGER trg_unit11_school_finding_evidence_no_update
BEFORE UPDATE ON unit11_school_finding_evidence
BEGIN
    SELECT RAISE(ABORT, 'unit11_school_finding_evidence_append_only');
END;
CREATE TRIGGER trg_unit11_school_finding_evidence_no_delete
BEFORE DELETE ON unit11_school_finding_evidence
BEGIN
    SELECT RAISE(ABORT, 'unit11_school_finding_evidence_append_only');
END;
