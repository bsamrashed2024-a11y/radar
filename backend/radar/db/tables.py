"""قائمة أسماء الجداول المتوافقة مع الترحيلات الإضافية حتى Unit09/B08."""

TABLES: tuple[str, ...] = (
    # أ) التأسيس (3) — schema_version تُنشأ في migrations.py
    "schema_version", "data_sources", "exchanges",
    # ب) العملات والأسواق (5)
    "coins", "coin_identifiers", "markets", "market_pairs", "market_pair_links",
    # ج) الأسعار (3)
    "tickers", "ohlcv", "trades",
    # د) السيولة (2)
    "orderbook_snapshots", "liquidity_metrics",
    # هـ) المشتقات (4)
    "funding_rates", "open_interest", "liquidations", "long_short",
    # و) الحيتان وOn-chain (4)
    "whale_transactions", "wallet_clusters", "wallet_flows", "exchange_flows",
    # ز) المؤشرات (2)
    "indicators", "indicator_values",
    # ح) التحليل والأدلة (5)
    "strategies", "analysis_runs", "signals", "evidence", "evidence_links",
    # ط) الأخبار والأحداث (4)
    "news", "global_events", "listings", "analysis_evidence_snapshots",
    # ي) ذاكرة AI (3)
    "conversations", "messages", "message_evidence_refs",
    # ك) التنبيهات (3)
    "alert_rules", "alerts", "alert_history",
    # ل) جودة البيانات (3)
    "source_status", "data_quality", "data_gaps",
    # م) الذاكرة والتقييم (3)
    "signal_outcomes", "prediction_history", "backtest_runs",
    # ن) التدقيق والتتبع (2)
    "audit_log", "system_events",
    # س) الملخصات (3)
    "tickers_1h_summary", "orderbook_1h_summary", "whale_daily_summary",
    # س) الرؤية الخارجية للأسواق — الوحدة 6 (9)
    "external_markets", "external_instruments", "external_symbol_mappings",
    "external_ohlcv", "external_quotes", "macro_data", "market_source_status",
    "market_ingestion_log", "market_instrument_source_metrics",
    # B01 — provenance-complete observation storage (legacy tables preserved)
    "orderbook_observations", "orderbook_observation_levels", "orderbook_stream_state",
    "funding_observations", "open_interest_observations", "long_short_observations",
    "liquidation_events", "capability_evidence", "leverage_observations",
    # B03 — provenance-first news and event intelligence
    "news_sources", "news_intelligence_items", "news_item_revisions",
    "event_intelligence", "event_intelligence_revisions",
    "macro_release_events", "macro_release_revisions",
    "macro_series_registry", "macro_series_access_reviews", "event_news_links",
    # Unit 09 — immutable canonical on-chain observation storage
    "onchain_observations", "onchain_finality_events", "alert_records",
    # Unit 22 — append-only, provenance-aware AI evidence
    "unit10_indicator_snapshots", "unit11_school_findings", "unit11_school_finding_evidence",
)

TABLES_SET: frozenset[str] = frozenset(TABLES)
EXPECTED_TABLE_COUNT: int = 83
