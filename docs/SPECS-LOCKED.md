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
