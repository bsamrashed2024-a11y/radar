-- B03 Unit 17: auditable, versioned links between sourced news items and events.
CREATE TABLE event_news_links (
  event_id TEXT NOT NULL REFERENCES event_intelligence(event_id),
  item_id TEXT NOT NULL REFERENCES news_intelligence_items(item_id),
  link_revision INTEGER NOT NULL CHECK (link_revision > 0),
  link_state TEXT NOT NULL CHECK (link_state IN ('CANDIDATE','REVIEWED','REJECTED')),
  match_method TEXT NOT NULL CHECK (match_method IN (
    'EXPLICIT_REFERENCE','OFFICIAL_REFERENCE','MANUAL_REVIEW','ENTITY_CANDIDATE','TOPIC_CANDIDATE'
  )),
  rationale TEXT NOT NULL,
  reviewer TEXT,
  source_id TEXT NOT NULL REFERENCES news_sources(source_id),
  source_family_snapshot TEXT NOT NULL,
  recorded_at TEXT NOT NULL,
  PRIMARY KEY(event_id,item_id,link_revision)
);
CREATE INDEX idx_event_news_links_item ON event_news_links(item_id,event_id);
CREATE INDEX idx_event_news_links_state ON event_news_links(link_state,recorded_at);
