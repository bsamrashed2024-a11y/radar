# Unit 16 — Macroeconomics and Economic Releases

**Batch:** B03 (paired with Units 15 and 17)  
**Specification status:** DRAFT — OWNER / TECHNICAL REVIEW REQUIRED  
**Implementation status:** NOT STARTED — NO ACCEPTANCE  
**Dependencies:** Units 03–06 source/provenance and B03 shared event/timestamp contracts.  
**Governance:** FREE-FIRST; BASELINE-MASTER-LOCKED + ADDITIVE ONLY.

## 1. Scope

Normalize official/public macroeconomic indicators and scheduled economic releases relevant to crypto markets: policy rates, inflation, employment, growth, liquidity, bond yields, central-bank balance sheets, energy and other approved series. Candidate providers are official statistical agencies, central banks, FRED/ALFRED and EIA where access is free and permitted. API keys, if optional, remain in environment secrets and are never requested in chat or committed.

A macro observation is not a crypto quote. Units, seasonal adjustment, frequency, geography, benchmark and revision semantics are mandatory.

## 2. Series registry

Each series definition includes:
- stable series ID, provider and native series ID;
- display name, definition, geography and responsible institution;
- unit, scale, currency, frequency and seasonal-adjustment metadata;
- observation-period start/end and publication/release timestamp;
- vintage start/end or revision identifier where the source provides it;
- received/ingested/evaluated timestamps;
- source URL, license/terms and provenance;
- source state, completeness and freshness independently represented.

Unknown units or frequency must remain `UNVERIFIED`; do not convert or aggregate incomparable series.

## 3. Vintage and look-ahead rules

Historical queries must return the value actually available at the requested historical `as_of` time. Revised data must not replace the originally published vintage in a backtest. Preserve revision history append-only and expose both first-release and latest-revised views as distinct queries.

Publication time is not the observation period. Never assume a monthly value was available on the first day of that month. Future releases are calendar events, not observations. Missing release times remain missing.

## 4. Calendar and release state

Scheduled releases must be represented with source timezone, UTC conversion, expected/actual time state and later revision/cancellation. A schedule is not an observed release. Daylight-saving transitions, holidays, rescheduling and delayed publication must be tested.

## 5. Validation and calculations

Validate provider schema, numeric parsing, unit consistency, frequency, observation dates, revision/vintage order and source identity. Any derived transformations require a named formula/version, unit conversion definition and full input lineage. No silent interpolation or forward-fill across missing observations. Any permitted carry-forward must be an explicit consumer policy, not source data.

## 6. Tests and acceptance

Cover revised vintages, backdated corrections, duplicate releases, future values, naive timestamps, daylight-saving changes, unit mismatch, frequency mismatch, missing periods, provider outage, rate limits, 403/451 and source schema changes.

Acceptance requires official-source provenance, immutable vintage-aware storage, point-in-time query tests, unit/frequency validation, deterministic transformations, integration/full regression and exact-head evidence. No claim that a macro variable caused a crypto move without a separate causal study.

## Shared B03 contract

This unit MUST implement the shared source envelope, timestamp semantics, typed entity identity, append-only correction lineage and point-in-time/as-of rules defined in [B03 Shared Evidence, Event and Time Contract](B03-SHARED-EVIDENCE-CONTRACT.md). Unit-specific records remain separate; do not collapse news, macro observations and event hypotheses into a single status or confidence field.
