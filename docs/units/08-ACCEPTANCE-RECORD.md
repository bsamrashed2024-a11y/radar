# Unit 08 — Limited-Scope Acceptance Record

**Status:** `NOT ACCEPTED — NO-GO`  
**Record type:** evidence docket / acceptance preparation, not approval  
**Selected candidate scope:** Binance USD-M only, with metric-specific raw/partial semantics  
**Verified implementation main:** `0b5d78f1b002821ff12d512536ed619618556635`  
**Relevant exact tested implementation heads:** PR #52 `2a11c6c128af311d75f91e005151214f9659d1fc`; PR #54 `bc222a9dc8ce5f46385758a627c18f7c22312f1a`; PR #70 `29889a3bf3e81f0e1517f28b525429ffb5e063d7`; PR #71 `e750af11997ab8448f2638cd3c0b83629ccc79b2`; PR #74 `755fc4222744cec29cc91e4f41cb440c7d61cd09`  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST

## 1. Candidate scope and registry state

| Venue | Derivatives registry | Candidate status |
|---|---|---|
| Binance USD-M | `READY_FOR_TEST` | Candidate only; not `SUPPORTED` |
| Bybit, OKX, Coinbase, Kraken, KuCoin, Gate.io, Bitget, MEXC, HTX | `ADAPTER_REQUIRED` | Excluded |

## 2. Metric-specific candidate boundary

- **Funding:** settled historical funding only. Predicted funding is not supported. Preserve raw rate and documented interval/convention; unknown interval stays unknown; no annualization is inferred.
- **Open interest:** preserve raw provider value/unit. Where native unit is not established by the endpoint/contract metadata, retain `OTHER`; no inferred base/quote/USD conversion.
- **Long/short:** global all-account population only, with population identity preserved. No mixing with top-trader, position-based or other endpoint populations.
- **Liquidations:** public stream represents the largest liquidation order per symbol per 1000 ms interval. This is sampled/partial evidence, not a complete liquidation tape or total liquidation volume.
- **Leverage:** computed leverage, liquidation price and liquidation-risk estimates are disabled in B01. No denominator, formula, maintenance tier or margin assumption is invented.
- **Contract coverage:** dated futures/inverse contracts are excluded unless exact contract identity, expiry, multiplier, denomination and settlement semantics are independently established.

## 3. Exact evidence currently recorded

| Change | Exact tested head | CI evidence | Result |
|---|---|---|---|
| Liquidation reconnect replay dedupe (PR #52) | `2a11c6c128af311d75f91e005151214f9659d1fc` | A0a 52548577255; A0b 52548577372; A0c 52548577178; Unit 04 52548577294 | All SUCCESS; 628 passed / 27 skipped / 1 warning |
| Historical observation read boundary (PR #54) | `bc222a9dc8ce5f46385758a627c18f7c22312f1a` | A0a 52549510528; A0b 52549510514; A0c 52549510651; Unit 04 52549510563 | All SUCCESS; 631 passed / 27 skipped / 1 warning |
| Funding next-settlement UTC validation (PR #70) | `29889a3bf3e81f0e1517f28b525429ffb5e063d7` | A0a 52607951346; A0b 52607951395; A0c 52607951281; Unit 04 52607951214 | All SUCCESS; 1 additional test; aggregate count recorded in ledger |
| Historical liquidation event read (PR #71) | `e750af11997ab8448f2638cd3c0b83629ccc79b2` | A0a 52608578687; A0b 52608578742; A0c 52608578661; Unit 04 52608578759 | All SUCCESS; historical event read only |
| Historical liquidation structural integrity (PR #74) | `755fc4222744cec29cc91e4f41cb440c7d61cd09` | A0a 52609736643; A0b 52609736629; A0c 52609736738; Unit 04 52609736620 | All SUCCESS; regression 1 additional test family |

PR links: [#52](https://github.com/bsamrashed2024-a11y/radar/pull/52), [#54](https://github.com/bsamrashed2024-a11y/radar/pull/54), [#70](https://github.com/bsamrashed2024-a11y/radar/pull/70), [#71](https://github.com/bsamrashed2024-a11y/radar/pull/71), [#74](https://github.com/bsamrashed2024-a11y/radar/pull/74).

The current exact main after PR #78 also passed the complete backend regression at PR #78 head: A0a run [52614030414](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030414), 690 passed / 27 skipped / 1 warning; baseline 674 passed / 27 skipped / 1 warning. This is an aggregate repository count, not a Unit-08-only count.

## 4. Data integrity and historical limitations

- Derivative historical reads must use the stored observation identity and must not infer per-observation integrity from current mutable stream state.
- Historical derivative rows can explicitly return `NOT_STORED` for continuity/integrity where the schema does not persist that evidence; freshness remains `UNASSESSED` and production eligibility false.
- Liquidation event identity uses provider event ID where documented, otherwise a deterministic source/market-scoped composite identity with collision limitations. Reconnect replay tests reject duplicate identity across connection epochs.
- Per-metric persistence failures are isolated; a failure in current OI does not block historical OI or long/short writes.

## 5. Explicit exclusions and owner decisions

- Nine non-Binance derivatives venues remain `ADAPTER_REQUIRED`.
- No production `LIVE`, `SUPPORTED` or `CONTINUOUS` claim; no scheduler or automatic retry.
- U08-OD-02: no multiplier or denomination is guessed. Raw value/unit retained until versioned provider metadata is validated.
- U08-OD-05: global all-account population remains distinct; no cross-population or cross-venue aggregate.
- U08-OD-07: computed leverage, liquidation price and liquidation-risk calculations disabled in B01.
- Funding interval/convention unknown => no annualization. OI unit `OTHER` => no unsupported conversion. Liquidation samples => no complete totals.
- Freshness, retry, retention, clock-skew, request/concurrency and capability-revalidation policies remain unset.
- No public API or Radar AI tool.

## 6. Outstanding acceptance gates

| Gate | Current result | Required before partial acceptance |
|---|---|---|
| §10 traceability | PENDING | Map each in-scope requirement to exact code/test/evidence and mark exclusions |
| Contract identity | PARTIAL | Verify all candidate market rows are exact Binance USD-M contracts; document excluded dated/inverse coverage |
| Funding | PARTIAL | Prove raw/settled classification, interval handling and no annualization when unknown |
| OI | PARTIAL | Prove raw unit preservation and `OTHER` fail-closed conversion; no inferred USD |
| Long/short | PARTIAL | Prove global all-account population identity and non-comparability with other populations |
| Liquidations | PARTIAL | Prove sampled scope, replay dedupe, raw amount/unit and historical read limitations |
| Leverage | EXCLUDED | Keep disabled; do not calculate or publish leverage/liquidation estimates |
| Historical integrity/freshness | PARTIAL | Keep `NOT_STORED`/`UNASSESSED` visible and production eligibility false |
| Live/integration | UNVERIFIED FOR CONTINUITY | Point-in-time connectivity is not continuous derivatives service; optional live skips are not passes |
| Per-unit test counts | NOT SEPARATED | Produce Unit 08-only unit/integration/live counts from exact tested SHA |
| Independent acceptance | PENDING | Reviewer sign-off and owner approval on this exact scope |

## 7. Merge and current status

- Relevant implementation merges are recorded in `B01-EXECUTION-LEDGER.md`; latest main: `0b5d78f1b002821ff12d512536ed619618556635`.
- **Decision: NOT ACCEPTED / NO-GO.** This docket records a limited-scope candidate and existing evidence, not completion. Upgrade only after outstanding gates and separate approval are recorded.
