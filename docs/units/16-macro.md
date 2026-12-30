# Unit 16 — Macro-Economic Data and Releases

Batch: B03 (paired with Units 15 and 17)
Specification status: DRAFT — official-source contract, capability unverified
Implementation status: NOT STARTED
Governance: BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## Purpose and boundaries
Provide a vintage-aware, unit-safe record of macroeconomic observations, releases, policy decisions and revisions relevant to digital assets. This unit supplies dated evidence, not causal claims or trade direction.

In scope: series registry, official/public source adapters, release-calendar metadata, observation values, units, frequency, seasonal adjustment, reference period, release time, vintage/revision history, provenance and read-only queries.

Out of scope: paid terminals, unlicensed redistribution, guessed backfill, silently revised historical values and macro forecasts presented as observations.

## Series and observation contract
A series definition includes stable series ID, source ID, official title, geography/jurisdiction, publisher, unit, currency if applicable, frequency, seasonal-adjustment method, methodology/version, source URL and coverage limitations.

Each observation includes stable observation/release IDs; series ID; reference period; source value and explicit normalized value only when conversion is versioned; unit/scale/currency/frequency/seasonal-adjustment metadata; release_at, published_at, received_at, evaluated_at and vintage_at as distinct UTC-aware fields; source payload hash; revision relation; source status, data state, capability and quality state. Initial, previous, consensus and actual values are recorded only when explicitly supplied by an identified source. Consensus is never synthesized.

Never infer release time from the reference period. Missing values remain missing. Preserve source precision; do not coerce through binary floats.

## Vintage and revision policy
Every received vintage is append-only. A revised value creates a new version linked to the prior version, with revision time and reason when supplied. Historical as-of queries return the vintage available at that historical instant, preventing revised-vintage look-ahead. Never rewrite the original observation or imply a revision was known before publication.

## Source governance
Prefer official, free, public sources such as national statistical agencies, central banks, treasury/debt offices and documented public statistical portals. Candidate publishers may include FRED, BLS, BEA, Federal Reserve, ECB, Eurostat, World Bank and IMF; every exact series and endpoint remains UNTESTED until access terms, cadence, units and vintage behavior are tested. Candidate listing is not a support claim. Respect rate limits, access restrictions and 403/429/451 distinctions.

## Time, comparability and normalization
Preserve source timezone and original precision beside UTC-normalized instants. Distinguish reference period, scheduled release, actual publication, Radar receipt/evaluation and vintage time. A calendar estimate is not a release observation. DST transitions require tests.

Never compare different units, scales, currencies, geographies, seasonal adjustments or methodologies without an explicit versioned conversion. Percentage points differ from percent changes. Index rebasing, currency conversion and annualization require named formulas and source timestamps. Preserve raw values alongside normalized values.

## Radar AI contract
Read-only outputs include series/release IDs, source, reference period, release/vintage timestamps, units, seasonal adjustment, raw/normalized values, revision chain, source status and limitations. AI must avoid hindsight leakage and cannot write or forecast through this unit.

## Required tests
Vintage/as-of queries before and after revisions; late/duplicate releases; DST and timezone cases; missing/future/malformed timestamps; release schedule drift; unit/scale/currency/seasonal-adjustment mismatch; preliminary/suppressed/revised observations; 403/429/451; outage and malformed payload; no future vintage in historical queries; decimal serialization; append-only history; full exact-head regression.

## Acceptance boundary
Unit 16 remains PENDING until official adapters and vintage semantics are evidenced per series, comparability is enforced, revision/as-of and negative tests pass, integration and exact-head reports exist, and independent acceptance is recorded. No source coverage or continuous update claim is implied.


## Source readiness register

See [Units 15–17 Source Readiness and Evidence Register](15-17-source-readiness.md). This register is an evidence template only; it does not approve a source or endpoint.
