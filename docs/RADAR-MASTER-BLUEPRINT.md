# Radar Bsam Rashd ALAreeqi — Master Blueprint
> Status: BASELINE DRAFT — authoritative direction, not a claim that every historical discussion has already been reconciled.
> Baseline inspected: main @ c8f2a713516c9b987d29a58334aaa54f14a5a22f (2026-12-25 snapshot).
> Working rule: BASELINE-MASTER-LOCKED + ADDITIVE ONLY.

## 1. Purpose and product promise
Radar is a multi-market intelligence and decision-support application. It must discover and analyze the asset/market itself rather than hard-code a tiny shortlist (not BTC/ETH/SOL-only and not a fixed Top 3). It must cover established, newly listed, low-cap and meme assets when reliable source coverage exists. It connects market structure, technical evidence, derivatives, liquidity, on-chain/whale activity, macroeconomics, news and verified public events. It presents evidence-backed scenarios and risks, never certainty or fabricated probability.

The application is named **Radar Bsam Rashd ALAreeqi**. The user's registered animated logo and brand identity are authoritative assets and must not be replaced by an invented identity.

## 2. Non-negotiable governance
1. **BASELINE-MASTER-LOCKED + ADDITIVE ONLY:** preserve existing accepted behavior. Do not delete, silently replace, weaken, rename or regress a baseline feature. Changes are additive unless the user explicitly approves a breaking change.
2. Before/after evidence is required for every change that could affect existing behavior: changed-file list, diff against the protected baseline, tests, regression report, and explicit compatibility statement.
3. No merge to `main`, force push, history rewrite, branch-protection change, or closure of existing PRs without explicit user approval.
4. No guessing. An undocumented or unavailable capability is `ADAPTER_REQUIRED`, `UNVERIFIED`, or `BLOCKED`, never silently marked complete.
5. FREE-FIRST / ZERO COST: prefer free/open-source tiers and public/free sources. No paid API, paid hosting, subscription, credit purchase, or new recurring cost without explicit user approval. Disclose quotas, keys, attribution, terms and limits.
6. No fabricated prices, candles, news, exchange status, market coverage, freshness, AI output, confidence, forecast accuracy or “Live” label. Fixtures/mocks must be visibly identified as MOCK/TEST_FIXTURE and never masquerade as production observations.
7. Every market observation must retain source, instrument identity, timestamp, retrieval time, timezone, unit, cadence/freshness, status and provenance needed to audit it.
8. Separate implementation status from evidence status. Passing deterministic tests does not prove provider uptime, global coverage, trading profitability or predictive accuracy.
9. Never expose API keys, tokens, private credentials or secret values in code, logs, docs, screenshots or reports.

## 3. Product experience and identity
- Mobile-first Progressive Web App first; APK/native packaging is a later delivery path, not a reason to compromise the PWA.
- Arabic and English are complete application languages. Language switching must be immediate and consistent across screens, forms, settings, alerts, errors, explanations and AI; Arabic uses RTL, English LTR. No accidental mixed-language UI.
- Brand palette: background `#0A0F1E`, neon green `#00FF88`, gold `#FFD700`, white text; Cairo font for Arabic. Respect the registered logo/animation.
- Keep the interface simple and uncluttered. Do not hide the universe behind a fixed Top-N list. Each visible card, button, indicator and alert should lead to a meaningful detail/explanation/action.
- Home/radar overview must show honest source/status/freshness information. Do not use a fabricated static “updated 10 seconds ago” or imply continuous updates where the mode is batch/periodic.
- Provide a full searchable/listable asset universe with filters and a route to each asset detail.
- Detail-screen direction previously specified: back navigation; symbol/name; price/change; favorite and alert controls; Radar Score and its evidence; indicators and timeframes; chart (clearly experimental if applicable); saturation; support/resistance; exchanges/platforms; analysis schools and strategies; news; conditional meme-specific section; Ask Radar; summary and scenario/risk presentation. Exact screen contract and acceptance cases must be refined against current frontend before implementation.

## 4. Market universe and coverage
- Do not restrict discovery to a few large coins. Discover supported spot/perpetual instruments from configured exchanges, plus new listings and meme assets where source evidence exists.
- Initial exchange set requested: Binance, Bybit, OKX, Coinbase, Kraken, KuCoin, Gate.io, Bitget, MEXC and HTX. Keep each connector independent; report per-exchange capability and status.
- Do not treat a failed endpoint as proof that an entire exchange is unavailable. Distinguish HTTP 403 `access_denied` from HTTP 451 `geo_blocked`; 403 alone is not proof of geographic blocking. Validate payloads, not only HTTP 200.
- Coverage must be explicit (PARTIAL vs comprehensive). Do not claim global coverage from a finite adapter set.

## 5. Analysis scope
The target is broad, evidence-based market context, not a single-indicator signal generator:
- Market regime: bull, bear, sideways, volatile, unclear; include confidence only after calibration and disclose uncertainty.
- Technical analysis across the agreed timeframe set: 5m, 10m, 15m, 30m, 1h, 2h, 4h, 6h, 12h, 24h/1d and 1y. Derived intervals must be identified as derived, not native.
- Requested breadth: approximately 50 analysis schools and 12+ strategies in the later specification (earlier discussions also mentioned 50 strategies/schools; reconcile exact catalog before implementation—do not silently choose one count). Catalog and definitions require their own acceptance matrix.
- Indicators, momentum/trend/volatility/volume, market structure, support/resistance, saturation, cross-timeframe agreement and conflicting evidence.
- Order book, liquidity, spread, depth, slippage, spoofing/manipulation warnings and wash-trading filters, with limitations clearly disclosed.
- Derivatives: open interest, funding, long/short ratios, liquidations, basis and squeeze conditions where a source supports them.
- On-chain and whale activity where chain/source coverage is actually available.
- Fear & Greed with source, observation time and explanation.
- New listings, meme-coin-specific risk and token metadata where verifiable.
- News and events: economy, inflation, interest rates, central banks, regulation, ETFs, politics, wars/geopolitics, companies, public figures/influencers and verified social/public commentary. Correlate events with markets cautiously; distinguish fact, report, opinion, rumor and model inference.
- Multi-source evidence families must prevent duplicate/correlated indicators from inflating a score. Record family, dependency and weighting rationale.
- Radar Score must be explainable, reproducible and versioned. Data Trust Score is separate from market-direction assessment.

## 6. Forecasting and risk
- Forecasts are scenarios with supporting evidence, counter-evidence, invalidation conditions, time horizon and risk—not guarantees.
- Do not show numerical probability/confidence until a documented calibration process supports it. No invented percentages.
- Track forecasts prospectively and evaluate calibration, accuracy, drift and failure cases; preserve point-in-time inputs to avoid look-ahead bias.
- Separate research/analysis from trade execution. No autonomous trading or order placement is authorized by this blueprint.
- Clearly disclose missing, stale, delayed, revised or conflicting sources.

## 7. Data and architecture direction
- Python-heavy backend with FastAPI as a real early integration/API layer, not a decorative placeholder.
- PWA frontend is a display, exploration, alert-control and Radar-AI-query client; heavy ingestion, normalization, scoring, orchestration and historical processing belong in backend services.
- Keep exchange connectors independent, with native WebSocket adapters where supported and CCXT/shared interfaces where appropriate; never assume CCXT provides every capability or equivalent quality.
- SQLite is suitable for portable development; design migrations and repositories so Supabase Free can be used for development/optional deployment without hard coupling. No paid hosting commitment.
- Provider switching for AI (none/Gemini/Groq as previously discussed) must be configurable and isolated behind a provider interface. A provider being configurable does not mean a key, quota or live integration exists.
- External-market families are separate from crypto instruments and require explicit contracts. Preserve spot vs futures identity; daily/weekly series are not intraday quotes.
- Persist source provenance, normalized units, observation periods, retrieval times, revisions/vintages where available, data quality, status, audit trail and model/version lineage.
- Data source tiers 0–3 and source trust/coverage definitions must be explicitly documented before production weighting.
- DataGate, StreamEngine, Data Trust, audit_log and Radar Intelligence Memory are architectural concepts that require contracts and tests; do not claim full completion merely because a directory or class exists.

## 8. Data honesty and freshness
- Run modes: batch, periodic, continuous. Expose the actual mode and measured delay/status.
- A provider's expected cadence, observation period, publication delay and retrieval freshness are different concepts and must not be conflated.
- Initial TTL of 300 seconds was discussed as a starting policy; apply per-source/per-series overrides and freshness contracts rather than treating 300 seconds as universal.
- A stale source must be marked stale; do not serve an expired quote merely because it remains in cache.
- Goldprice.dev spot metals in the Unit 06 candidate are delayed 15 minutes, free/keyless, PARTIAL; public display requires visible attribution. Yahoo futures remain separate.
- EIA daily/weekly series are observation series, not streaming quotes. EIA vintage/revision capture is not yet present in the Unit 06 candidate; revised EIA data must not be used for point-in-time backtests until revision/vintage handling is implemented.
- FRED/ALFRED vintage intervals are retained where supplied. Live FRED/EIA access requires the relevant free registered API keys; secret values must never be documented.
- The current Unit 06 candidate's six market families are crypto, metals, energy, forex, equities and macro; coverage is PARTIAL and not universal. See `UNIT-06-DATA-SOURCES.md`.

## 9. Alerts
Smart alerts are a core product capability, subject to real platform limits:
- In-app bell/alert center, user-controlled sound, and PWA/device notifications where browser/OS permission and capability permit.
- Early-opportunity alerts only when evidence and freshness satisfy configured gates; never invent rise percentages or certainty.
- Configurable priority, mute, schedule/quiet hours, thresholds and alert types.
- Deduplicate repeated events; support cancellation, reversal/invalidated-signal and source-stale alerts.
- Show why alert fired, source evidence, timestamp, horizon, invalidation and uncertainty.
- Explicitly test behavior while app is foregrounded, backgrounded and closed for each supported browser/device. Do not promise background delivery where platform/browser service-worker/permission restrictions prevent it.
- Alert engine must distinguish generated, queued, delivered, displayed, acknowledged and failed states.

## 10. Radar AI
Radar AI is intended to be a natural Arabic-capable conversational assistant, not a static FAQ:
- Understand Arabic (including dialect, spelling errors and conversational context) and English; answer in the selected language.
- Contextually understand all app sections, current asset, indicators, source status, freshness, alerts, market context and user-visible analysis.
- Explain every indicator, score, strategy and warning in plain language, with evidence/source links and uncertainty.
- Ask clarifying questions only when essential; do not hallucinate data or claim access to data it cannot retrieve.
- Remember prior analyses/preferences only through an explicit, auditable memory design with privacy controls and retention rules.
- Proactively surface meaningful opportunities/risks only when configured and supported by evidence; challenge/revisit its own prior scenarios and record outcomes.
- Future capability requests: specialized multi-agent analysis, voice input/output and image/chart input. These are roadmap items until implemented and tested.
- Separate status of the AI provider, Radar AI orchestration and market-data engine; one being available does not imply the others are live.
- Switchable provider architecture (none/Gemini/Groq) and free-tier quota/cost controls; no paid model without approval.

## 11. Quality, security and operations
- Tests must be separated and reported as unit/component, deterministic integration/mock, package/acceptance, regression, provider-live, device/browser and end-to-end where applicable.
- Report exact passed/failed/skipped counts and why tests were skipped. A skipped live test is not a pass.
- Each unit requires an acceptance matrix, negative cases, source/provenance checks, regression checks, evidence artifact and reviewer sign-off.
- Protect baseline by comparing changes against the approved base SHA and checking changed paths/behavior.
- Keep audit logs for important data and decision events; do not log secrets or unnecessary personal data.
- Document privacy, data retention, rate limits, retry/backoff, circuit breakers, provider incidents, operational recovery and cost/usage limits.
- Use reproducible test fixtures with explicit labels; test malformed payloads, unit mismatch, timestamp/freshness, duplicates, missing fields, provider denial and stale cache.
- Accessibility and mobile usability are part of acceptance, not optional polish.

## 12. Delivery and authority
This blueprint is the direction-setting source. Detailed contracts, ADRs, unit specs and execution ledger provide implementation-level authority. If documents conflict, stop and record the conflict; do not let an agent guess. The user is final authority for product decisions, paid services, breaking changes and merges.


---

# 12. RADAR AI — FULL PRODUCT AND SYSTEM SPECIFICATION (EXPANDED)

## 12.1 Product boundary
Radar AI is the in-app conversational intelligence layer. It is not the market-data provider, not the scoring engine, not an exchange connector, and not a claim that a language model independently knows live prices. It may explain and orchestrate capabilities only through authenticated, typed backend contracts. The UI must distinguish:
- AI provider availability (none/Gemini/Groq and request status).
- Radar AI application/orchestrator availability.
- Market-data source availability and freshness.
- Analysis-engine readiness and result status.

A green AI-provider indicator must never imply that market data is current or that every specialist agent is available.

## 12.2 Conversation surfaces and interaction contract
The chat screen must specify and test:
- New conversation, conversation list, search, rename, archive/delete subject to retention policy, and resume.
- Message composer, send, cancel/stop generation, retry, copy, share, and clear error/retry states.
- Streaming response where supported; otherwise an honest waiting/progress state.
- Context chips for selected asset, timeframe, market, and active screen; user can inspect/remove contextual attachments.
- Evidence cards with source name, observation time, retrieval time, delay/freshness, trust state, and a deep link to the originating Radar screen.
- Structured answer blocks: short answer, evidence, counter-evidence, interpretation, scenario, invalidation, risks, missing data, and next useful question.
- Explicit “not available” behavior when the backend has no authorized data or agent.
- Arabic/English full localization, RTL/LTR, keyboard/screen-reader behavior, mobile layout and accessible focus states.
- Loading, empty, offline, timeout, rate-limit, provider-error, malformed-response, and partial-agent-failure states.
- No silent submission of private chat history or unrelated personal data to a provider.

## 12.3 User intent and routing
The orchestrator classifies each request into one or more typed intents: explain, asset_lookup, asset_analysis, compare_assets, market_overview, indicator_explanation, news_event_research, portfolio/risk education (read-only unless separately approved), alert_configuration, historical_comparison, forecast_review, and general_conversation.
For every routed task it records: request ID, intent, selected asset(s), timeframe(s), locale, data requirements, selected agents, permissions, timeout budget, provider, and trace ID. Ambiguous requests trigger one concise clarification; they must not trigger a guessed trade or external action.

## 12.4 Required agent catalogue and contracts
Each agent must have a versioned contract containing: purpose; allowed intents; required inputs; output JSON schema; source/data dependencies; freshness threshold; timeout; retry policy; failure codes; confidence semantics; evidence references; prohibited actions; unit/integration tests; and fallback behavior. Agents return typed findings, not free-form untraceable claims.

| Agent ID | Responsibility | Required output / guard |
|---|---|---|
| market_regime | Bull/bear/sideways/volatile/unclear regime | Regime, horizon, evidence, transition conditions; no certainty |
| technical_analysis | Trend, structure, indicators, multi-timeframe agreement | Per-indicator values, formula/version, timeframe, missing inputs |
| liquidity_orderbook | Spread, depth, imbalance, slippage, liquidity zones | Venue/instrument/time, depth window, limitations; spoofing is suspicion not fact |
| whale_onchain | Large transfers, wallet flows, holder concentration | Chain, address/entity attribution quality, block/time, source; never guess wallet identity |
| derivatives | OI, funding, basis, long/short, liquidations, squeeze | Venue/contract/settlement/time; do not mix spot and derivatives |
| volume_flow | Volume anomalies, turnover, taker flow where available | Baseline window, normalized units, venue coverage |
| news_event | News discovery, verification, event classification | Publisher, publication/retrieval time, fact/claim/opinion/rumor label |
| macro_intelligence | Rates, inflation, employment, energy, metals, FX, equities | Series ID, unit, geography, period, release/vintage; no intraday misrepresentation |
| meme_listing | New listings, token metadata, meme risk | Contract/network, listing venue/time, liquidity/ownership risks; unverified metadata flagged |
| manipulation_risk | Wash-trading signals, spoofing patterns, abnormal prints | Observable evidence and alternative explanations; no unsupported accusation |
| correlation | Cross-asset correlation and lead/lag exploration | Window, sampling, regime, caveat that correlation is not causation |
| risk | Exposure-independent market risk and scenario invalidation | Risk factors, severity rationale, invalidation and missing evidence |
| strategy_lab | Evaluate approved strategy definitions | Versioned rules, input set, costs/slippage, benchmark, out-of-sample metrics |
| backtesting | Point-in-time replay and leakage controls | Dataset vintage, split, fees, slippage, survivorship/look-ahead checks |
| data_trust | Freshness, completeness, provenance, consistency | Per-source trust dimensions and reasons; separate from directional score |
| research | Multi-source research synthesis | Search scope, source list, contradiction map, claim provenance |
| forecast_evaluation | Prospective forecast scoring/calibration/drift | Frozen forecast ID, horizon, outcome rule, calibration sample size |
| counter_thesis | Challenge the leading interpretation | Strongest opposing evidence, alternate explanation, falsification conditions |
| education | Explain indicators, concepts and app features | Educational framing; distinguish explanation from personalized financial advice |

The 18 roles above are logical capabilities. They do not require 18 separate paid models or processes. They may be implemented as deterministic services, lightweight prompts, shared model calls, or adapters, provided each contract and evidence trail remains independently testable.

## 12.5 Orchestration lifecycle
1. Authenticate the user and apply access/consent policy.
2. Parse language, intent, entities, timeframe and requested output.
3. Load only relevant conversation memory and user-approved app context.
4. Build a data requirement plan; query backend services, never fabricate missing observations.
5. Run Data Trust checks before analytical interpretation.
6. Select the smallest sufficient agent set; parallelize independent work and preserve dependency order.
7. Collect typed agent results with trace IDs and evidence references.
8. Run counter-thesis/risk review for consequential market interpretations.
9. Detect disagreements, stale inputs, missing sources and incompatible instruments.
10. Synthesize a localized answer; label facts, derived metrics, interpretation and scenarios separately.
11. Persist conversation and audit metadata according to retention policy.
12. Return answer plus evidence/deep links and capability limitations.

## 12.6 Memory model
Memory is divided into independently governed stores:
- Conversation history: user-visible messages and timestamps.
- Short-term session context: selected coin/timeframe/screen and recent turns.
- User preferences: only explicit or permitted preferences; editable and deletable under policy.
- Analysis memory: immutable references to prior analysis snapshots and input versions.
- Forecast ledger: frozen forecast, horizon, invalidation and later outcome.
- Agent evaluation memory: aggregate quality/error metrics, not private user content by default.

Memory retrieval must be scoped to the current request, explainable, permission-checked and bounded. Deletion/retention must cover derived indexes and provider-side retention where controllable. No sensitive profile inference. “Learning” means measured evaluation and approved model/configuration updates; do not silently train on private conversations.

## 12.7 Provider abstraction and cost control
Define a provider interface for none/Gemini/Groq and future providers. It must expose capability metadata, model identifier, token/request limits, timeout, retry, structured-output support, streaming support, error mapping and cost estimate where known. API keys stay server-side. Default provider may be none until user configures an authorized key. No automatic paid fallback, model upgrade or billing activation. Provider status is not the same as agent readiness.

## 12.8 Safety, financial and action boundaries
Radar AI is decision support, not guaranteed prediction. It must not place orders, move funds, connect wallets for signing, or autonomously trade. Any future external action requires a separate explicit product decision, permission model and confirmation UX. It must never claim to be the user's financial advisor. No fabricated win rate, certainty, target or percentage probability. Recommendations/scenarios must show downside, invalidation and uncertainty; educational and informational answers remain available when evidence is insufficient.

## 12.9 Radar AI acceptance matrix
- AI-CHAT-001: Arabic dialect, spelling variation and English queries route to correct intent.
- AI-CHAT-002: conversation resumes with correct scoped context and no cross-user leakage.
- AI-CHAT-003: no-source question returns a clear limitation, not an invented fact.
- AI-CHAT-004: every market claim links to typed evidence and source freshness.
- AI-CHAT-005: spot, futures, chain, currency, unit and timeframe are never silently mixed.
- AI-CHAT-006: partial agent failure produces a partial answer with explicit warning.
- AI-CHAT-007: conflicting agents trigger counter-thesis and visible disagreement.
- AI-CHAT-008: provider none/invalid key/quota/timeout/rate limit are handled safely.
- AI-CHAT-009: switching provider does not change app data truth or scoring semantics.
- AI-CHAT-010: no secrets or unrelated private data appear in client payloads/logs.
- AI-CHAT-011: forecast is frozen before outcome and later evaluated without look-ahead.
- AI-CHAT-012: UI passes Arabic RTL, English LTR, mobile, keyboard and accessibility tests.
- AI-CHAT-013: user can inspect and manage conversation history under documented retention rules.
- AI-CHAT-014: no trading/order/fund-transfer capability is exposed.
A test is PASS only with exact command, fixture/provider mode, commit SHA and report evidence. Unimplemented capabilities remain ROADMAP or ADAPTER_REQUIRED.

# 13. Alert and proactive intelligence contract
Alerts are a separate backend capability consumed by Radar AI and UI. Every alert includes stable ID, rule/version, asset/instrument, trigger observation, source provenance, trigger time, severity, deduplication key, expiry/cancel condition, freshness state and explanation. Alert lifecycle: candidate → validated → delivered → acknowledged/muted → expired/cancelled/reversed. Repeated triggers must be deduplicated and cooldown rules documented. Delivery channels (in-app, sound, PWA/browser/device) are independently capability-tested; background/closed-app delivery is never claimed without real device/OS proof. User controls include per-asset/type priority, quiet hours, mute, sound, frequency and cancellation. AI may explain an alert but cannot manufacture its trigger.

# 14. Screen and interaction inventory — required contract per screen
For every screen, document: route/entry point; user goal; visible components; each button/card action; loading/empty/error/offline states; API request/response schema; permissions; localization; accessibility; analytics/privacy; navigation/back behavior; tests; screenshots or browser/device evidence.
Minimum inventory to reconcile against the actual frontend:
- Home/Radar overview and market status.
- Full asset universe, search, filters, sort and new listings.
- Asset detail and chart/timeframe selector.
- Indicator explanation and analysis-school catalog.
- Strategy catalog and strategy detail/performance.
- Radar Score and Data Trust breakdown.
- Alerts inbox, alert rules and notification settings.
- Radar AI chat, history and evidence detail.
- News/events and macro dashboard.
- Exchange/source status and data coverage.
- Favorites/watchlist.
- Settings, language, privacy, data controls and AI provider configuration.
- Help/education, diagnostics and offline/PWA install states.
This is an inventory target, not proof all screens already exist. Compare every route against current frontend source before implementation.

# 15. Documentation and batch execution policy
The agreed documentation set is exactly 32 planned files: six reference documents plus one standalone specification for each Unit 01–26. Work is performed in coherent multi-file batches; the files remain separate and independently owned. A batch must list its files, requirement IDs, dependencies, intended changes, cross-file consistency checks and evidence. Do not create extra permanent documentation files without explicit user approval. Do not reduce content to preserve the file count: place every requirement in the appropriate one of the 32 files or an existing code/test artifact. Preserve the six reference-file roles and 26 unit-file roles. Batch completion requires review of all changed files together, links/IDs checked, no duplicated conflicting rule, and ledger update.
