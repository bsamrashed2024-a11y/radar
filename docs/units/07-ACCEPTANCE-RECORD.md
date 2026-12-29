# Unit 07 — Limited-Scope Acceptance Record

**Status:** `NOT ACCEPTED — NO-GO`  
**Record type:** evidence docket / acceptance preparation, not approval  
**Selected candidate scope:** Binance + Bybit + OKX SPOT order-book fixture profiles only  
**Verified implementation main:** `0b5d78f1b002821ff12d512536ed619618556635`  
**Final adapter PR tested head:** `fc371467db546b1f4a4dceca1c80b64bff9c7dba` (PR #78)  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST

## 1. Candidate scope and registry state

| Venue | SPOT orderbook registry | Evidence tier | Included in candidate? |
|---|---|---|---|
| Binance | `FIXTURE_VERIFIED` | Deterministic fixture profile | Yes |
| Bybit | `FIXTURE_VERIFIED` | Deterministic fixture profile | Yes |
| OKX | `FIXTURE_VERIFIED` | Deterministic fixture profile | Yes |
| Coinbase | `PROFILE_REQUIRED` | No verified profile | No |
| Kraken | `PROFILE_REQUIRED` | No verified profile | No |
| KuCoin | `PROFILE_REQUIRED` | No verified profile | No |
| Gate.io | `PROFILE_REQUIRED` | No verified profile | No |
| Bitget | `PROFILE_REQUIRED` | No verified profile | No |
| MEXC | `PROFILE_REQUIRED` | No verified profile | No |
| HTX | `PROFILE_REQUIRED` | No verified profile | No |

`FIXTURE_VERIFIED` is not `SUPPORTED`, `LIVE`, freshness or continuity evidence.

## 2. Exact CI evidence available

PR #78 added the OKX profile and was tested on exact head `fc371467db546b1f4a4dceca1c80b64bff9c7dba`, based on `0b8522dcedf753de29e891b590ffb6931111d243`.

| Evidence | Run | Result | Notes |
|---|---:|---|---|
| A0a Governance Gate | [52614030414](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030414) | SUCCESS | D6 PASS; complete backend regression 690 passed / 27 skipped / 1 warning; baseline 674 passed / 27 skipped / 1 warning |
| A0b HTTP Status Policy | [52614030370](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030370) | SUCCESS | Exact-head deterministic regression |
| A0c Source Provenance Gate | [52614030526](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030526) | SUCCESS | Exact-head deterministic regression |
| Unit 04 Connector Tests | [52614030457](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030457) | SUCCESS | Backend suite and point-in-time connectivity job |
| Exact-head check runs | PR #78 | 5/5 SUCCESS | All check runs reference the exact tested head |

Artifacts:
- A0a regression report: [18183953869](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030414/artifacts/18183953869)
- A0a main-baseline report: [18184606916](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030414/artifacts/18184606916)
- Unit 04 report: [18183248243](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030457/artifacts/18183248243)
- Point-in-time connectivity evidence: [18185165138](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030457/artifacts/18185165138)

Observed environment: GitHub Actions hosted Linux runner, Python 3.11.18, pytest 8.3.3. A0a commands:
`PYTHONPATH=/tmp/radar-main/backend pytest tests -ra --tb=short --html=/tmp/a0a-main-baseline-report.html --self-contained-html` (baseline), then `pytest tests -ra --tb=short --html=a0a-regression-report.html --self-contained-html` (PR head). The aggregate report is not a Unit-07-only test count.

The 27 optional live-market tests are skipped/unverified, not passes. The connectivity probe is point-in-time and does not establish continuous order-book service.

## 3. Implementation evidence included in candidate

- Binance SPOT profile: fixture-tested snapshot/diff handling; registry remains fixture-only.
- Bybit V5 SPOT profile: fixture-tested REST snapshot and WebSocket orderbook delta handling; checksum remains unsupported.
- OKX V5 SPOT profile: REST snapshot and public `books` channel; `seqId`/`prevSeqId` bridge/chain validation; empty same-sequence heartbeat; non-empty same-sequence rejection; sequence rollback requires a new snapshot; zero-quantity deletion; checksum explicitly unsupported.
- Shared B01 writer/read service includes provenance, stream-state, orderbook-level structural validation, historical integrity boundaries and transactional persistence tests.
- OKX test correction: the gap fixture now first establishes the snapshot bridge, then introduces a real subsequent chain gap. The implementation was not weakened to satisfy an invalid test expectation.

## 4. Explicit exclusions and owner decisions

- No production `LIVE`, `SUPPORTED` or `CONTINUOUS` claim.
- Freshness, continuity window, resync/retry budget, clock-skew tolerance, request/concurrency budget, retention/compaction and capability-evidence revalidation remain unset.
- U07-OD-02 depth bands and U07-OD-03 slippage target sizes remain unavailable; no values are inferred from test fixtures or legacy field names.
- U07-OD-04 retains the fail-closed safe default: locked/crossed books are rejected; no venue exception is enabled.
- No production resync worker, scheduler, public route or Radar AI tool.
- Spoofing/wall-persistence is a probabilistic heuristic, not proof of manipulation.

## 5. Outstanding acceptance gates

| Gate | Current result | Required before partial acceptance |
|---|---|---|
| §11 traceability | PENDING | Map each in-scope requirement to exact code, test and evidence; mark exclusions explicitly |
| Structural integrity | PARTIAL EVIDENCE | Confirm all snapshot/header/level identity and malformed-level cases are mapped |
| Sequence/snapshot bridge/gap/reset | Fixture evidence exists | Complete per-venue test traceability and failure-state assertions |
| Metrics | PARTIAL / POLICY-DEPENDENT | Separate spread/imbalance from disabled depth-band/slippage outputs; verify formula versions and unit contracts |
| Historical read boundary | Implemented with tests | Complete exact identity/source isolation traceability |
| Stale/freshness | UNASSESSED | Keep production eligibility disabled; deterministic injected test policy only |
| Spoofing/wall persistence | NOT ACCEPTED | Verify tests and preserve heuristic-only wording, or explicitly exclude |
| Internal AI context | OUT OF SCOPE | No AI tool exists in B01; do not claim one |
| Integration/live | POINT-IN-TIME ONLY | No continuity claim; optional-live skips remain unverified |
| Per-unit test counts | NOT SEPARATED | Produce Unit 07-only unit/integration/live counts from exact tested SHA |
| Independent acceptance | PENDING | Reviewer sign-off and owner approval on this exact scope |

## 6. Merge and current status

- PR #78 merged by squash: `0b5d78f1b002821ff12d512536ed619618556635`.
- Registry marks Binance/Bybit/OKX orderbook `FIXTURE_VERIFIED`; remaining seven venues `PROFILE_REQUIRED`.
- **Decision: NOT ACCEPTED / NO-GO.** This docket records a limited-scope candidate and evidence, not completion. Upgrade only after the outstanding gates and separate approval are recorded.
