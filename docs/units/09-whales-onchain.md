# Unit 09 — Whale, On-Chain and Smart-Money Intelligence

**Batch:** B05 — Whale / on-chain intelligence foundation  
**Specification status:** IMPLEMENTATION CONTRACT — PARTIAL RUNTIME EVIDENCE  
**Implementation status:** PARTIAL — OBSERVATION CONTRACT + SQLITE PERSISTENCE + ONE BOUNDED ETHEREUM ERC-20 RPC ADAPTER; NOT ACCEPTED  
**Governance:** FREE-FIRST; BASELINE-MASTER-LOCKED + ADDITIVE ONLY  
**Consumers:** Units 11 (analysis schools), 12 (BSAM ALARYQY strategy), 18 (opportunity scanner), 19 (scoring/calibration), and 14 (historical validation).

## 1. Purpose and non-goals

Unit 09 converts publicly observable blockchain and exchange-flow evidence into traceable, time-bounded observations. It covers large transfers, wallet/entity labels, exchange inflows/outflows, accumulation/distribution hypotheses, token-holder concentration, supply movements, bridge and contract activity, and protocol-specific on-chain metrics.

It is an evidence and observation layer, not a price oracle, identity service, trade executor, or guarantee of future price direction. A large transfer does not by itself mean buying, selling, accumulation, distribution, or manipulation. Exchange-labelled transfers may be internal wallet maintenance, custody changes, OTC settlement, or operational movement. Every interpretation must preserve alternative explanations and uncertainty.

Only public and lawfully accessible data may be collected. Do not bypass access controls, geographic restrictions, paywalls, rate limits or source terms. No paid data provider, paid RPC, paid indexer or subscription may be enabled without explicit owner approval.

## 2. Coverage and source registry

The source registry must be versioned and identify, per network/provider:
- chain/network ID, native asset and supported token standards;
- public RPC, explorer, public dataset or official protocol endpoint;
- provider name, endpoint class, source URL, access terms and any usage limits;
- whether the endpoint is public, keyless, optional-key, rate-limited or adapter-required;
- observed block height, block time, finality/confirmation policy and reorg support;
- source reliability tier and known coverage limitations;
- enabled state (default disabled until explicitly configured and tested);
- source schema/version, ingestion adapter version and last successful observation.

Candidate networks are not presumed supported merely because they are named. Each network/endpoint requires its own adapter, test fixtures and provenance evidence. A public explorer page is not proof of a complete historical dataset.


## 2A. Implemented narrow public-source slice (PR #126)

The current candidate adds one explicitly bounded, read-only Ethereum mainnet ERC-20 Transfer adapter using PublicNode's keyless HTTPS RPC endpoint (`https://ethereum-rpc.publicnode.com`). PublicNode documents the endpoint as free without an account, shared and rate-limited; archive requests require a token. The adapter therefore:
- defaults to Ethereum chain ID 1 only and refuses a provider chain mismatch;
- requires an explicit token-contract allowlist and configured decimals;
- reads only `eth_chainId`, `eth_blockNumber`, bounded `eth_getLogs`, and block metadata via `eth_getBlockByNumber`;
- caps each query to a configured block span (default 100; hard maximum 1,000), and rejects future ranges;
- verifies returned contract, Transfer topic, indexed address shape, transaction/block hashes and log/block hash agreement;
- stores exact raw integer quantities and uses the existing Decimal normalization;
- classifies observations as PROVISIONAL or CONFIRMED using a configurable confirmation depth; CONFIRMED is not a universal chain-finality claim;
- records a point-in-time LIVE result only for the successful request batch, with shared-provider/rate-limit/allowlist limitations;
- fails closed on provider errors, malformed responses, schema drift, or block mismatch; it does not translate errors or empty data into inferred flow.

This is not a complete historical indexer. PublicNode documents shared rate limits and token requirements for archive requests. No archive access, complete backfill, other chain, native-asset event coverage, wallet attribution, exchange-label registry, whale threshold detector, USD valuation, continuous stream, or uptime guarantee is claimed. Endpoint: https://ethereum-rpc.publicnode.com. Source documentation: https://ethereum.publicnode.com/.

## 3. Canonical observation contract

Every observation must carry:
- immutable observation ID and deterministic idempotency key;
- chain ID, block height/hash, transaction hash, transaction index and log/event index where applicable;
- asset contract/native asset ID, token standard, decimals and raw integer amount;
- normalized amount only when decimals and asset identity are verified;
- sender/recipient address strings and address-role classification, without claiming a real-world identity;
- event type (transfer, mint, burn, swap, bridge, staking, unlock, exchange-flow or protocol-specific);
- block timestamp, first-seen time, received time, ingested time and evaluated time separately, all UTC-aware;
- source/provider, adapter version, source reference, payload hash and retrieval metadata;
- confirmation/finality state, reorg state, completeness and freshness;
- origin and data state independently represented: MOCK, TEST_FIXTURE, ADAPTER_REQUIRED, LIVE, DELAYED, PARTIAL, UNAVAILABLE, ERROR, STALE;
- evidence quality and limitations.

Store raw integer quantities losslessly. Floating-point conversion is prohibited for token quantities, prices or USD valuations where precision can change interpretation; use Decimal or integer base units. USD value must include quote source, quote timestamp, conversion method and freshness. If no defensible valuation exists, keep USD value unavailable rather than estimating it.

## 4. Whale-event detection

A transfer may be marked as a candidate large transfer only when its threshold policy is explicit and versioned. Thresholds must be asset/network aware and may use verified native amount, circulating-supply fraction, liquidity-relative size or a validated USD value. No universal hard-coded USD threshold is allowed.

Each detector result must expose:
- detector ID/version and threshold policy ID/version;
- exact observed quantity and unit;
- comparison window and as-of timestamp;
- source coverage and confirmation state;
- reason for classification and missing evidence;
- alternative interpretations and invalidation conditions.

Do not label a transfer “whale buying” or “whale selling” from transfer direction alone. Use neutral labels such as LARGE_TRANSFER, EXCHANGE_INFLOW_CANDIDATE, EXCHANGE_OUTFLOW_CANDIDATE, MINT, BURN, BRIDGE_MOVEMENT or UNCLASSIFIED until sufficient independent evidence supports a more specific interpretation.

## 5. Entity labels and address clusters

Address labels must have explicit provenance:
- official project/exchange publication;
- verified public explorer tag with provider and observation time;
- independently corroborated public attribution;
- unverified community label.

Labels are scoped by chain and time, carry confidence rationale as a qualitative evidence grade, and retain revision history. Never infer a person's identity from an address. Do not join addresses into one owner/entity solely because funds moved between them. Exchange hot/cold wallets, custodians, bridges, smart contracts, market makers and unknown addresses must remain distinct roles unless verified evidence justifies a relation.

Entity resolution must support competing labels and disputed states. A label change must not rewrite historical snapshots used by backtests.

## 6. Exchange flows and accumulation/distribution hypotheses

Exchange inflow/outflow requires a versioned registry of exchange-controlled addresses and explicit coverage boundaries. Unlabelled transfers cannot be counted as exchange flows. Transfers between wallets belonging to the same verified entity must not be double-counted as external flows.

Any accumulation/distribution hypothesis must identify:
- observed flows and the address-label evidence used;
- observation window and chain coverage;
- counter-evidence and plausible operational explanations;
- whether the result is a fact, a hypothesis or unavailable;
- exact as-of time and invalidation conditions.

Net exchange flow is not equivalent to spot buying/selling and is not a standalone price forecast. Missing exchange address coverage must return PARTIAL/UNVERIFIED, never zero flow.

## 7. Holder concentration, supply and tokenomics

Holder concentration metrics must define the holder universe, excluded contract/burn/bridge/exchange addresses, token standard, snapshot block and denominator. Show known coverage and unknown balances. Avoid presenting top-holder concentration as beneficial or harmful without context.

Supply metrics must distinguish total, circulating, locked, vested, bridged, burned, minted and staked quantities. Unlock schedules are forecasts/schedules until confirmed by on-chain evidence. Rebase tokens, wrapped assets, bridged representations, vesting contracts and duplicate token representations require explicit treatment.

## 8. Reorgs, finality and point-in-time integrity

- Preserve block hash and height; detect replaced blocks and orphaned observations.
- Define network-specific confirmation/finality policy and expose provisional vs finalized observations.
- Reorg corrections are append-only; downstream consumers must be able to reconstruct what was known at each as-of time.
- Never backdate ingestion or replace first-seen time with block time.
- Historical replay must use only observations available at the historical evaluation time.
- Gaps, provider outages, partial pagination, rate limits and indexer lag must be explicit. No silent interpolation, carry-forward or zero fill.

## 9. Downstream contract

Unit 09 publishes read-only, versioned observations and categorical findings. It does not produce trade instructions, orders, expected returns or uncalibrated probabilities.

- Unit 11 may consume on-chain findings as one evidence family among many; it must preserve provenance and avoid double-counting correlated signals.
- Unit 12 BSAM ALARYQY may use the evidence only after its input gate, freshness, conflict and risk contracts pass. Missing evidence must produce BLOCKED / `أدلة غير كافية`.
- Unit 18 may use Unit 09 to enrich candidate context, but cannot silently exclude or rank assets because an on-chain adapter is missing.
- Unit 19 owns scoring/calibration; Unit 14 owns leakage-safe historical validation.
- Consumers must not relabel ADAPTER_REQUIRED, MOCK, TEST_FIXTURE, PARTIAL or STALE data as LIVE.

## 10. Required test matrix

Tests must cover:
- deterministic transaction/log identity and idempotent replay;
- duplicate provider records and conflicting payloads;
- integer precision, token decimals, unknown contract and wrong chain;
- malformed addresses, unknown token standard and missing block metadata;
- timestamp timezone errors, future timestamps and publication/ingestion distinction;
- reorg, orphaned block, confirmation transitions and finality policy;
- partial pagination, rate limit, timeout, 403/451 and provider schema drift;
- unknown exchange labels, disputed labels, label revisions and historical as-of queries;
- internal exchange transfers vs external flows and double-count prevention;
- missing valuation, stale quote and incompatible units;
- concentration denominator/coverage and excluded-address policy;
- mint/burn/bridge/wrapped-token duplication;
- large-transfer threshold boundaries and missing-threshold fail-closed behavior;
- false accumulation/distribution interpretations and counter-evidence;
- MOCK/TEST_FIXTURE/ADAPTER_REQUIRED isolation from LIVE;
- no look-ahead leakage in historical replay.

## 11. Acceptance gates

Unit 09 cannot be accepted until all of the following are evidenced on one exact candidate SHA:
1. Owner-reviewed source/network scope and terms/access review.
2. Versioned source registry and adapter contracts.
3. Deterministic, append-only schema and migration review, with all old migrations untouched.
4. At least one explicitly scoped public-source adapter with provenance, rate-limit and failure tests; no blanket support claims for other networks.
5. Reorg/finality and historical as-of tests.
6. Whale threshold, exchange-label, flow and concentration tests, including negative cases.
7. Complete backend regression and required governance/provenance gates.
8. Mock, deterministic integration and point-in-time live evidence reported separately; optional-live skips remain UNVERIFIED.
9. Independent review and explicit owner acceptance.

Until then: **NOT STARTED / NOT ACCEPTED**. The specification is not evidence that a live on-chain feed exists.
