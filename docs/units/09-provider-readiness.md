# Unit 09 — Provider and Chain Readiness Register

**Status: NOT READY — OWNER DECISIONS AND SOURCE EVIDENCE REQUIRED**  
**Scope: preparation only; no production adapter, chain coverage, or WHALE classification is approved.**  
**Governance: BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE**

This register prevents candidate providers or public endpoints from being mistaken for approved capabilities. A row remains UNTESTED until evidence is attached for the exact chain, endpoint, capability and tested code SHA.

## 1. First-wave owner decision

| Decision | Current value | Required evidence / action |
|---|---|---|
| First chain/network | OWNER_DECISION_REQUIRED | Explicit owner selection of one chain/network and environment |
| First asset standards | OWNER_DECISION_REQUIRED | Exact native/token standards and contract identity rules |
| Initial use case | Raw observations only | No inferred whale classification until thresholds are approved |
| Provider selection | UNTESTED | Complete a provider row below and verify public/free terms |
| Historical depth | UNVERIFIED | Establish provider coverage and pagination limits |
| Finality policy | OWNER_DECISION_REQUIRED | Chain-specific confirmation/finality and reorg handling |
| Retention policy | OWNER_DECISION_REQUIRED | Local retention, append-only corrections and replay rules |
| Attribution policy | OWNER_DECISION_REQUIRED | Evidence sources, confidence categories, expiry and conflict handling |
| Large-flow thresholds | OWNER_DECISION_REQUIRED | Raw-only until chain/asset-specific threshold and valuation rules are approved |
| Persistence/migration | BLOCKED | Inventory existing schema, migrations, repositories and consumers first |

No chain is selected by this document. No provider is considered supported by appearing in the register.

## 2. Provider capability evidence matrix

Create one row per chain × network × provider × endpoint × capability. Do not combine different chains or endpoints into one approval.

| Field | Required evidence |
|---|---|
| Chain/network | Canonical chain ID, network name, environment |
| Provider and endpoint | Provider identity, exact public endpoint and official documentation |
| Terms/free tier | Official terms URL, free-tier limits, permitted use and redistribution |
| Access constraints | Authentication/key requirement, geographic restrictions, account requirements |
| Rate limits | Requests/second, daily quota, concurrency, burst limits, Retry-After behavior |
| Pagination | Maximum page/range, cursor semantics, ordering and gap detection |
| Historical coverage | Earliest available block/time, retention/pruning and archive limitations |
| Data capabilities | Blocks, transactions, logs, token transfers, traces, balances, historical calls |
| Finality/reorg | Confirmation/finality semantics, reorg notification or reconciliation support |
| Timestamp semantics | Block timestamp origin, precision and known provider lag |
| Failure behavior | 403/429/451/5xx, timeout, malformed and partial responses |
| Verification | Fixture IDs, deterministic test report, tested code SHA, verification date |
| Result | UNTESTED / PARTIAL / FIXTURE_VERIFIED / VERIFIED_LIMITED / UNAVAILABLE |
| Revalidation | Owner-approved revalidation interval or OWNER_DECISION_REQUIRED |

### Candidate evaluation rows

| Chain/network | Provider/endpoint | Capability | Free terms verified | Limits/history verified | Fixture/test evidence | Status |
|---|---|---|---|---|---|---|
| Not selected | Not selected | Not selected | NO | NO | NONE | OWNER_DECISION_REQUIRED |

## 3. Attribution evidence register

For every proposed address/entity label, record:
- address and chain ID;
- claimed entity and exact scope (exchange, bridge, treasury, contract, service);
- primary evidence URL/source and capture time;
- independent corroboration, if any (syndicated copies are not independent);
- confidence category and rationale;
- first-seen, last-verified and expiry/revalidation date;
- conflicts, prior labels and append-only correction references.

Provider-supplied labels alone are insufficient. Unknown or conflicting ownership remains UNKNOWN; no identity, intent, exchange direction or manipulation claim may be inferred from a transfer alone.

## 4. Large-flow and valuation decision register

Until owner approval, implementation may preserve raw native-unit observations only. It must not emit WHALE, rank events by USD value, or call transfers accumulation/distribution.

Any later threshold proposal must specify chain, asset/contract, decimals, threshold unit, supply/liquidity basis, valuation source/time, conversion method, stale-quote behavior, bridge/internal-transfer treatment, version and boundary tests. Missing or stale valuation fails closed.

## 5. Persistence and schema inventory

Before proposing a migration, attach a point-in-time inventory at the implementation base SHA:
- all existing chain, block, transaction, token, wallet and address-label tables;
- migration history and immutable migration hashes;
- repositories, queries, API routes and downstream consumers;
- current identity keys and uniqueness constraints;
- SQLite/PostgreSQL portability implications;
- preservation and rollback strategy.

No destructive migration, fabricated backfill, or reinterpretation of legacy rows is permitted. Corrections and reorgs must be append-only.

## 6. Definition of Ready checklist

Unit 09 implementation remains blocked until all are evidenced:
1. Owner selects one first-wave chain/network and asset standards.
2. At least one exact provider/endpoint has verified free terms, access/geography, quotas, pagination and historical coverage.
3. Transaction/event identity, finality, reorg and correction semantics are specified and fixture-tested.
4. Attribution evidence/confidence/expiry/conflict policy is approved.
5. Large-flow policy is approved, or scope is explicitly limited to raw observations with no WHALE label.
6. Retention and schema inventory are complete.
7. Exact-SHA deterministic tests and full regression plan are ready.

A checked box must link to evidence. A blank or unknown field is a blocker, not an invitation to guess.

## 7. Current disposition

**NOT READY / NOT ACCEPTED.** Only provider-neutral contracts and deterministic TEST_FIXTURE preparation are permitted. No live adapter, API, migration, paid RPC/indexer, credential, production threshold, WHALE label, or chain-coverage claim is authorized by this register.
