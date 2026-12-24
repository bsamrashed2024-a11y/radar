-- Unit 04 additive migration: allow unresolved exchange identifiers.
-- A symbol match alone is not identity proof; coin_id must remain NULL.
CREATE TABLE coin_identifiers_new (
  id              TEXT PRIMARY KEY,
  coin_id         TEXT REFERENCES coins(id),
  source          TEXT NOT NULL,
  platform        TEXT NOT NULL DEFAULT '',
  external_id     TEXT NOT NULL,
  network         TEXT NOT NULL DEFAULT '',
  contract_addr   TEXT,
  is_primary      INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0,1)),
  created_at      TEXT NOT NULL,
  UNIQUE(source, external_id, platform, network)
);
INSERT INTO coin_identifiers_new
  (id, coin_id, source, platform, external_id, network, contract_addr, is_primary, created_at)
SELECT id, coin_id, source, platform, external_id, network, contract_addr, is_primary, created_at
FROM coin_identifiers;
DROP TABLE coin_identifiers;
ALTER TABLE coin_identifiers_new RENAME TO coin_identifiers;
CREATE INDEX idx_ci_coin ON coin_identifiers(coin_id);
