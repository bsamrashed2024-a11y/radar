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
