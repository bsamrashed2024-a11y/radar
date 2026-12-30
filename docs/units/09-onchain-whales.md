# Unit 09 — On-Chain Flows and Whale Intelligence

**Batch:** B05 (paired with Unit 20 — Radar Memory / Meme Intelligence)  
**Specification:** DRAFT BASELINE — SOURCE COVERAGE UNVERIFIED  
**Implementation:** PROVIDER-NEUTRAL TEST CONTRACTS ONLY; PRODUCTION ADAPTERS NOT STARTED  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## 1. Purpose
Collect and explain verifiable on-chain observations and large-flow events while separating blockchain observations from inferred wallet identity, ownership, intent or market impact. A large transfer is not automatically an exchange inflow/outflow, a whale sale, accumulation or manipulation.

## 2. Scope
- Independent chain-specific read-only adapters.
- Transaction, transfer, token, wallet and block identity with finality/reorganization state.
- Native asset/token flow normalization without mixing units or chains.
- Wallet/entity attribution with explicit evidence and confidence class.
- Large-flow candidate detection using configurable, versioned thresholds.
- Exchange/contract/bridge/treasury tagging only when evidenced.
- Provenance, freshness, coverage gaps, deduplication and historical reads.
- Explainable read-only event payloads for Units 20, 19 and 22.

Excluded: custody, signing, private keys, transfers/trading, unsupported ownership inference, price-impact prediction, paid RPC/indexers without approval, and universal chain-coverage claims.

## 3. Data truth and chain boundary
Each adapter is scoped by chain ID/network, asset standard, provider, endpoint capability, block semantics and tested code version. No cross-chain identity or token equivalence is assumed.

Observation states:
- OBSERVED_ONCHAIN — transaction/log/transfer verified against declared provider and chain.
- PENDING_FINALITY — observed but not finalized under documented chain policy.
- REORGED_OR_ORPHANED — invalidated by reorganization/provider correction.
- INDEXER_DERIVED — provider/indexer-derived result with method and coverage limits.
- ATTRIBUTION_INFERRED — wallet/entity association supported by evidence, not a chain-native fact.
- UNVERIFIED, PARTIAL, STALE, ADAPTER_REQUIRED, UNAVAILABLE or ERROR.

A provider response or address label alone does not prove ownership. Attribution carries evidence source, observed date, scope, confidence class and revalidation policy. Unknown ownership remains UNKNOWN.

## 4. Whale and large-flow definition
A whale event is a large-flow candidate, not a claim about intent or identity. Detection is chain/asset-specific and versioned; one fixed USD threshold must not be applied across assets, chains or liquidity regimes.

Possible threshold bases: native units, circulating-supply fraction or verified USD notional. Each requires asset decimals/contract identity, valuation source/time if USD is used, bridge/internal-transfer handling and a recorded parameter version.

Until the owner approves threshold policy and valuation source, the system may emit raw transfer observations only. It must not label records WHALE. No production whale-size threshold is invented here.

## 5. Required observation contract
Where available, each record includes:
- chain/network ID, block number/hash/time and finality state;
- transaction hash, event/log index and deterministic observation ID;
- from/to address, asset contract/mint, decimals and native amount;
- provider/source ID, source/received/evaluation timestamps;
- source tier, origin, data state, completeness, freshness and capability;
- direction relative to a tagged entity only when attribution is evidenced;
- USD valuation only with quote source/time, conversion method and staleness;
- attribution class, evidence IDs, confidence category and last verification time;
- duplicate/bridge/internal-transfer classification with reason;
- adapter, normalizer and contract versions.

Missing values remain null with reason codes. Unknown decimals, identity, valuation or finality cannot be guessed.

## 6. Duplicate, bridge and entity controls
- Stable event identity uses chain ID + transaction hash + log/event index or the chain's canonical equivalent.
- Bridge transfers are linked only when a verifiable bridge mapping exists; both sides are not counted as independent net flows.
- Exchange hot/cold labels require evidence and revalidation.
- Wallet clusters require explicit clustering method/version and evidence.
- Inflow/outflow summaries disclose incomplete address coverage.
- Use categorical attribution evidence levels until numerical confidence is calibrated.
- Reorgs/provider corrections append correction events; historical evidence is not silently overwritten.

## 7. Free-first source policy
Prefer public RPC, documented free tiers and open datasets. Measure source feasibility, limits, geography, retention and completeness per chain/provider. Free does not imply unrestricted, reliable or complete.

Public RPC, Blockchair/Etherscan free access where available, and open DeFi data endpoints are candidates only. No adapter or chain capability is approved until tested. No keys, paid tiers, proxies or new runtime dependencies without owner approval.

## 8. Integration
Unit 03 owns trust/provenance/freshness; Unit 04 owns connector identity/capability; Unit 05 owns stream lifecycle. Unit 09 owns chain observation normalization and attribution evidence. Unit 20 owns meme intelligence and Radar Intelligence Memory as separate subsystems; it may consume Unit 09 events but cannot rewrite source truth. Unit 19 consumes verified evidence with family IDs to prevent double counting. Unit 22 receives read-only context with unknown attribution/coverage limits. No Unit 09 event directly becomes a buy/sell signal or calibrated forecast.

## 9. Persistence and API
No migration is approved. Inventory existing chain/token/wallet tables, migrations, repositories, endpoints and consumers before implementation. Preserve migration history and existing rows. Design chain-aware composite identity and finality/reorg correction. Assess SQLite portability to PostgreSQL/Supabase. Use additive migrations only; legacy rows remain explicitly unverified. No destructive pruning or fabricated backfill.

## 10. Required tests
Chain/network/asset identity and decimals; transaction/log deduplication and replay idempotency; reorg/orphan/late-arrival/correction; pending vs finalized; bridge linking without double counting; unknown/conflicting/expired wallet attribution; incomplete exchange mappings; native amount vs USD valuation time/unit; threshold boundaries and unapproved-threshold fail-closed; rate limits/outage/malformed/partial pagination; provenance/freshness/history; no chain mixing or fake labels; exact-SHA full regression.

## 11. Definition of Ready and acceptance
Implementation requires an approved first-wave chain/provider matrix, free-tier/rate-limit evidence, attribution policy, large-flow threshold policy and retention decision. Until then, only provider-neutral contracts and deterministic fixtures may be prepared; no production chain coverage or WHALE labels may be claimed.

Unit 09 remains PENDING until each enabled chain/provider pair has independent evidence, transaction/finality/reorg and attribution tests pass, coverage limitations are exposed, integration/full regression pass on exact SHA, and the acceptance matrix plus append-only ledger are updated.


## Provider readiness register

See [Unit 09 Provider and Chain Readiness Register](09-provider-readiness.md). The register is a decision/evidence template only; no chain or provider is selected or approved.


## Preparatory implementation — raw identity and replay contract

- Added provider-neutral, no-I/O contracts in backend/radar/b05/onchain.py for chain-scoped event identity, raw native-unit transfer observations, explicit finality states and idempotent replay classification.
- Event locator is opaque and must be canonicalized by a future chain adapter; no EVM/UTXO/account-chain event-index assumption is made.
- Block hash is excluded from stable event identity so reorg/provider corrections can be represented as append-only revisions; conflicting payload fingerprints are returned as CONFLICT and are never silently overwritten.
- No wallet attribution, USD valuation, WHALE label, provider, chain capability, database migration, API, secret, network I/O, new dependency or production adapter is included.
- Dedicated deterministic TEST_FIXTURE workflow: B05 run 52781111926 SUCCESS; artifact 18251709574. This is preparatory contract evidence only, not Unit 09 acceptance.
