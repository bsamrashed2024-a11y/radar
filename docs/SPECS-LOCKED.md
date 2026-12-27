# Radar — Locked Specifications and Guardrails
> Living control document. A lock can change only through a recorded user-approved decision (ADR).

## Locked
- Product: Radar Bsam Rashd ALAreeqi; preserve the user's registered animated logo and identity.
- Principle: `BASELINE-MASTER-LOCKED + ADDITIVE ONLY`.
- Cost: `ZERO COST — FREE FIRST — NO PAID SERVICES WITHOUT APPROVAL`.
- Truthfulness: no fabricated data, source status, freshness, confidence, probability or live claims.
- Unknown capability/source: `ADAPTER_REQUIRED` / `UNVERIFIED` / `BLOCKED`; never fake support.
- No merge to main, force-push, history rewrite or protection-setting change without explicit approval.
- Multi-asset discovery; no hard-coded BTC/ETH/SOL-only or fixed Top 3.
- Arabic/English full localization, RTL/LTR.
- Mobile-first PWA; later APK/native path.
- Visual tokens: #0A0F1E, #00FF88, #FFD700, white; Cairo Arabic; registered brand assets.
- Backend: Python + FastAPI as real integration layer; frontend must not own heavy analysis.
- Portable storage direction: SQLite development; Supabase Free compatibility without lock-in.
- Independent exchange connectors; requested initial set: Binance, Bybit, OKX, Coinbase, Kraken, KuCoin, Gate.io, Bitget, MEXC, HTX.
- Timeframes requested: 5m, 10m, 15m, 30m, 1h, 2h, 4h, 6h, 12h, 24h/1d, 1y; derived intervals labelled.
- Spot and futures must remain distinct; daily/weekly macro observations are not intraday quotes.
- Forecasts are scenarios with evidence/risk/invalidation; no uncalibrated probability.
- Data Trust Score is distinct from directional Radar Score.
- Evidence-family weighting prevents duplicate indicators from inflating score.
- Alerts require real source freshness and platform/device capability proof.
- AI provider, Radar AI service and market-data status must be separately represented.

## Approved execution sequence
User approved the sequence:
`A0 → A → B → C → D → E → F1 → F2 → G → H`
- A0: governance and baseline gates.
- A: Units 01–06.
- B/C: Units 07–10.
- D/E: Units 11–17.
- F1/F2: Units 18–20.
- G: API, UI, Radar AI and alerts.
- H: Units 24–26.
Exact mapping/titles for every unit must be copied from the user's approved standalone unit specifications; do not invent missing titles. **Unit 01 is BLOCKED pending its standalone specification** and must not be guessed or coded ahead of that gate.

## Explicit technical/source decisions
- HTTP 403 maps to `access_denied`; HTTP 451 maps to `geo_blocked`. A 403 alone is not evidence of geo-blocking.
- Initial general TTL discussion: 300 seconds; actual TTL must be source/series-specific and governed by freshness contracts.
- Spot metals are separate from continuous futures.
- Goldprice.dev: free/keyless, 15-minute delayed; public display attribution required.
- EIA daily/weekly series have explicit series IDs/cadence; not intraday quotes.
- FRED/ALFRED vintage intervals are retained where available.
- EIA vintage/revision capture is missing in current Unit 06 candidate; no point-in-time backtest using revised EIA observations until added.
- Unit 06 coverage across crypto/metals/energy/forex/equities/macro is PARTIAL, not global.
- Unit 06 is ingestion/storage only; it does not create analysis, forecasts, signals or probabilities.

## Items requiring explicit reconciliation before locking
- Historical discussions mention both “50 analysis schools” and “50 strategies/schools”, while a later specification states 50 schools and 12+ strategies. Preserve both notes and resolve exact catalog counts with the user before implementation.
- Full unit titles, acceptance criteria and exact dependencies for Units 01–26 must be imported from prior approved unit specifications; only the approved group/order and Unit 01 block are currently confirmed here.
- Confirm whether every listed timeframe is natively sourced or derived for each asset/source; never imply uniform support.
- Confirm final source Tier 0–3 definitions, scoring weights, calibration thresholds and retention/privacy policy in ADRs before production use.
- Confirm precise UI page inventory against the current frontend source before declaring screens complete.

## Detailed product and engineering locks

### Product and market scope
- Discover the broad supported asset universe: established assets, new listings and meme assets. Never hard-code BTC/ETH/SOL-only or a fixed Top 3. Every coverage claim must state which exchanges, chains and assets were actually queried.
- The ten requested exchange connectors are Binance, Bybit, OKX, Coinbase, Kraken, KuCoin, Gate.io, Bitget, MEXC and HTX. Each adapter is independent; one provider failure must not silently disable or fabricate another provider's data.
- Required timeframes: 5m, 10m, 15m, 30m, 1h, 2h, 4h, 6h, 12h, 24h and 1y. If derived, document derivation, candle alignment and completeness.
- Coverage domains: market regime, technical indicators, volume/flow, liquidity/order book, derivatives, on-chain/whales, sentiment/fear-greed, news/events, macro/economics, listings, meme risk and manipulation signals.
- Historical requirements mention 50 analysis schools and at least 12 strategies, with earlier discussion of larger catalogs. Exact names and definitions must be recovered from prior records; do not invent or silently reduce them.

### Radar AI and agent locks
- Radar AI is a context-aware assistant connected to authorized Radar APIs and evidence stores, not a chatbot pretending to know live app state.
- Specialist roles and the central orchestrator are logical capabilities, not a mandate to run separate paid models or processes. Prefer deterministic Python services where appropriate; invoke an LLM where language reasoning adds value.
- Gemini and Groq are optional switchable providers behind a provider interface. No-provider mode must leave core market/data functions usable. Secrets stay server-side.
- Every agent result must include task id, agent id/version, input snapshot/time, source references, freshness, trust/coverage, output schema, warnings, errors and completion state. Reject malformed, stale, unsupported or provenance-free outputs.
- Distinguish observed facts, derived calculations, interpretations, scenarios and calibrated probabilities. Numeric probabilities are prohibited until calibration, out-of-sample evaluation and monitoring are evidenced.
- Partition memory into conversation context, user-controlled preferences, analysis/audit history and model evaluation data. Chat history is not automatic model training. Provide retention/deletion controls and prevent cross-user leakage.
- No trade execution, account action, payment, paid API activation, deployment or destructive repository action without explicit owner authorization.

### Data truth and time
- Every datum records provider, endpoint/product, asset identity, observed_at, fetched_at, interval, unit/currency, raw/normalized distinction, delay, status and provenance.
- LIVE/CONTINUOUS/REAL_TIME labels require measured evidence. Otherwise use accurate states such as BATCH, PERIODIC, DELAYED, STALE, PARTIAL, UNAVAILABLE or UNVERIFIED.
- Preserve raw observations and revisions where licensing/storage allow. Do not use revised values in point-in-time backtests unless vintage/revision history is captured.
- Separate spot, futures, perpetuals, indices and derived prices. Never combine unlike instruments without an explicit transformation and label.
- Data Trust Score must expose component reasons. Duplicated indicators from one evidence family must not inflate confidence.
- Unknown source behavior is ADAPTER_REQUIRED; absent live evidence is UNVERIFIED, not success.

### UX and accessibility
- Every interactive card/button needs a defined destination/action, loading, empty, error and stale states, plus an accessible label.
- Arabic and English cover all screens, labels, validation, notifications, errors and AI responses. Switching language changes layout direction completely (RTL/LTR).
- Preserve registered logo/identity assets and approved palette #0A0F1E, #00FF88, #FFD700, white; Cairo for Arabic unless the owner approves a change.

### Change control
A proposed lock change must state the current rule, reason, alternatives, cost/security/data impact, affected files/units and migration/rollback plan. Wait for explicit owner approval before changing a lock.
