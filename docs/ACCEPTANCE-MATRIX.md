# Acceptance Matrix — Units 01–26

This is a gate template, not a declaration that any unit is complete. Every row requires evidence before acceptance.

**Global mandatory gates:** additive-only diff; no secrets; no unapproved costs; provenance and freshness; deterministic tests; integration tests where applicable; Live only when independently verified; rollback plan for schema changes; Arabic/English behavior where UI applies; no fabricated values or uncalibrated confidence.

| Unit | Required acceptance evidence | Required negative / failure tests | Status |
|---|---|---|---|
| 01 Foundation | Settings validation, structured logging, health/status API, startup/shutdown evidence | Invalid config, secret redaction, startup failure | Pending revalidation |
| 02 Database | Forward-only migrations, transaction integrity, 49-table compatibility baseline where applicable, audit-chain verification | Migration rollback, duplicate/replay, DB outage, no destructive reset outside isolated tests | Pending revalidation |
| 03 Data Trust | Provenance, source identity, freshness/TTL, quality scoring, status ownership | Spoofed source, stale/future timestamps, expired evidence, malformed payload | Pending |
| 04 Connectors | Capability matrix, adapter contract, per-exchange provenance | Unsupported capability must not return fabricated data; 403/451 distinction | Pending |
| 05 Stream Engine | WS lifecycle, timestamps, latency distribution, sequence/gap handling, reconnect and subscription recovery | Disconnect, duplicate, out-of-order, gap, stale stream, ack/nack failure | Pending revalidation |
| 06 Market Vision | Instrument/unit contract, source tier, point-in-time data, external gate, macro vintage | Spot/futures confusion, naive timestamps, clock skew, stale source, provider 403/404 | Pending |
| 07 Liquidity | Depth/order-book integrity, spread and liquidity metrics, provenance | Spoofed/crossed book, sequence gap, stale depth | Pending |
| 08 Derivatives | OI/funding/long-short/liquidation contracts, venue/time provenance | Missing capability, mixed spot/futures, stale funding/OI | Pending |
| 09 Whales | Wallet/entity attribution confidence, flow provenance, chain coverage | False attribution, duplicate flows, incomplete chain data | Pending |
| 10 Indicators | Deterministic indicator calculations and warm-up/period contracts | Insufficient history, NaN/zero division, timeframe leakage | Pending |
| 11 Schools | Reproducible rule definitions and evidence links | Contradictory signals and missing inputs | Pending |
| 12 Strategies | Explicit entry/exit/risk rules and versioning | Look-ahead bias, overfit, missing stop/fees | Pending |
| 13 Timeframes | All approved periods, derived-candle lineage and source timestamps | Missing history, incorrect 24h vs 1d, synthetic history | Pending |
| 14 Backtesting | Out-of-sample evaluation, fees/slippage, benchmark and sample-size report | Look-ahead, survivorship bias, leakage, insufficient sample | Pending |
| 15 News | Source, publication time, ingestion time, deduplication and relevance | Old/repeated/unverified story, timestamp ambiguity | Pending |
| 16 Macro | Official source, release/vintage timestamps, units and revisions | Look-ahead, revised-vintage leakage, unit mismatch | Pending |
| 17 Events | Event source, confidence, time window, impact rationale | Rumor presented as fact, unsupported causal claim | Pending |
| 18 Opportunity Scanner | Universe coverage, eligibility rules, evidence and risk output | Fixed top-N bias, missing-market data, duplicate evidence | Pending |
| 19 Scoring | Evidence-family weighting, calibration and model-risk report | Correlated evidence double-counting, uncalibrated confidence | Pending |
| 20 Memory / Meme | Explainable memory, token/contract risk, liquidity and holder concentration | Rug-risk blind spots, fabricated community metrics, unsafe contract assumptions | Pending |
| 21 PWA / Localization | Full Arabic/English strings, RTL/LTR, responsive flows, API integration | Missing translation, mixed language, broken navigation/offline behavior | Pending |
| 22 Radar AI | Context-bound tools for all modules, provider status, traceable answers | Hallucinated prices/status, unauthorized actions, prompt injection | Pending |
| 23 Alerts | Deduplication, delivery status, deep links, foreground/background tests | Stale/duplicate alerts, unsupported background claim | Pending |
| 24 Testing | Deterministic, integration and live suites separated; reports tied to SHA | Skips counted as pass, missing tests silently ignored | Pending |
| 25 Security | Secret/dependency/cost scans, permissions, audit and threat model | Secret leakage, unapproved paid dependency, privilege escalation | Pending |
| 26 Delivery | Reproducible PWA/APK build, signing and install verification | Unsigned/invalid artifact, exposed signing key, unverified install | Pending |

## Acceptance record

For each unit, append: commit SHA, exact command, pass/fail/skip counts, report link, data tier, approval/ADR reference, cost/dependency, reviewer, and unresolved exceptions. A skipped or unavailable test is never a pass.
