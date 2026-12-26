# Radar Execution Ledger

**Project:** Radar Bsam Rashd ALAreeqi  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY  
**Mode:** FREE-FIRST STUDENT MODE  
**Baseline branch:** `main`  
**Baseline HEAD verified:** `cec9d30cea2819a94770e13ebf415f46e1c237ee`  
**Baseline commit date (UTC):** 2026-12-26 (measured from the verified main commit metadata)  
**Working branch:** `fix/h01-main-pull-request-governance`

## Rules

- Never delete, replace, weaken, or silently disable an accepted baseline capability.
- No production implementation in A0a; governance and evidence only.
- No paid service, paid package, hosting, or external dependency without explicit approval.
- No merge to `main`, force push, or history rewrite.
- A unit is complete only with implementation evidence, tests, integration evidence, and acceptance review.
- Distinguish Mock, deterministic Integration, and Live provider evidence. Missing credentials, 403/451, unavailable endpoints, and skipped tests are **UNVERIFIED**, never PASS.
- Every result must identify the exact commit, command, outcome, and evidence location.

## Evidence baseline

See [audit-baseline.md](audit-baseline.md). The original audit at `c8f2a71` and run `51688265729` are retained as historical evidence only. The current measured baseline is `cec9d30`; current Unit 06 CI evidence and scope limits are recorded in the reconciliation section below. No historical test count is re-attributed to the current baseline.

## Current main reconciliation — 2026-12-26

- **Measured baseline:** `main @ cec9d30cea2819a94770e13ebf415f46e1c237ee`.
- **Merged Unit 06 work included in this baseline:** PR #9 (MetalCharts/EIA/FRED/Yahoo ingestion and source coverage), PR #12 (FastAPI-backed metals price cards), and PR #13 (scheduled GitHub Pages snapshot fallback).
- **Current Unit 06 CI evidence:** [run 51905632161](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51905632161) for PR #13 head `217c701`; core jobs succeeded. This does not establish tick-by-tick streaming or complete coverage of every external market family.
- **Separate pending work:** PR #14 for C-01 is not part of this baseline and must remain independent of H-01.
- **Governance gap at baseline:** A0a/A0b/A0c did not yet provide general pull-request checks for `main`; H-01 proposes repository workflow changes only. GitHub branch-protection settings remain owner-controlled.

## Unit register

| Unit | Scope | Status at baseline | Mock | Integration | Live | Last verified | Approval Ref | Data Tier | Cost / External Dependency |
|---|---|---|---:|---:|---:|---|---|---|---|
| 01 | Foundation / settings / logging / API base | Previously implemented; revalidation required | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | Free-first |
| 02 | Database / migrations / audit | Existing implementation; compatibility guard required | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | SQLite / Supabase Free target |
| 03 | Data Trust / DataGate | Partial; critical gaps recorded | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | Free-first |
| 04 | Exchange connectors / capability matrix | Partial; derivatives adapters unverified | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | Exchange public APIs |
| 05 | Stream Engine / WebSocket | Merged to main; ticker scope only, continuity not proven | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | Exchange public WS |
| 06 | Market Vision / external markets | Partial; selected external-market ingestion plus metals API and scheduled snapshot display; not a complete market-family implementation | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | FRED/EIA credentials optional; no paid source |
| 07 | Liquidity / order book | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 08 | Derivatives / leverage | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 09 | Whales / smart money | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 10 | Technical indicators | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 11 | Analysis schools | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 12 | Strategies | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 13 | Timeframes / multi-timeframe | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 14 | Backtesting / model validation | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 15 | News intelligence | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free RSS / GDELT where available |
| 16 | Macro / economics | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free official sources |
| 17 | Events / geopolitics | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free sources; provenance required |
| 18 | Opportunity scanner | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 19 | Scoring / consensus | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Calibration required |
| 20 | Radar memory / meme engine | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 21 | PWA / localization / RTL-LTR | Partial shell; API integration and full localization not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | Static hosting currently |
| 22 | Context-aware Radar AI | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Provider adapter; free-first |
| 23 | Alerts / notifications | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Push infrastructure may require adapter |
| 24 | Quality / regression testing | Baseline evidence recorded; coverage gaps remain | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | GitHub Actions |
| 25 | Security / governance | A0a governance baseline validated on dedicated branch; no merge to main | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | N/A | Free-first |
| 26 | Packaging / APK / delivery | Not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Signing key custody; no paid build service |

## Update protocol

Append a dated evidence row after every execution batch. Never overwrite prior outcomes. A later passing run does not erase a previous failure; it supersedes it only with a linked explanation and exact commit.


## A0a closure evidence — 2026-12-25

- **Validated branch HEAD:** `cd3be609b3189b7d56720a1212d74aedf4160737`
- **Workflow run:** [51846547123](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51846547123)
- **Exact-main retrospective regression:** 338 passed in 65.22s against `c8f2a713516c9b987d29a58334aaa54f14a5a22f`.
- **A0a branch deterministic regression:** 338 passed in 64.58s.
- **D6 guard:** PASS; 12 governance-only files; no matching hard-coded credentials in added lines; dependency manifests unchanged; protected migrations 001–004 unchanged.
- **Governance validator and isolated positive/negative D6 fixtures:** PASS.
- **Final CI repository status:** clean; `git status --porcelain` empty.
- **Reports:** [main baseline HTML](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51846547123/artifacts/17870889760) and [A0a regression HTML](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51846547123/artifacts/17870934983).
- **Scope:** A0a is validated on `chore/a0a-governance-baseline` only. No merge to `main`; no local workstation state is asserted.
- **Warnings:** pytest-asyncio configuration deprecation and GitHub Actions Node 20 deprecation were informational and did not fail the run.


## H-01 PR #15 evidence — 2026-12-26

- **Validated PR head:** `84bf1815cd14578112366f0fc8ba4b8cec068909` (PR #15; base `main @ cec9d30cea2819a94770e13ebf415f46e1c237ee`).
- **A0a Governance Gate:** [run 51989603047](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603047) — completed **success**. Job `governance-and-regression` passed exact-base resolution, D6 guard, isolated fixtures, governance validation, report uploads, and final integrity checks. Raw job log retrieved: exact-main retrospective regression **465 passed, 27 skipped**; PR-head deterministic regression **465 passed, 27 skipped**; D6 PASS.
  - [Main-baseline HTML artifact 17928725692](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603047/artifacts/17928725692)
  - [PR-head HTML artifact 17927524930](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603047/artifacts/17927524930)
- **A0b HTTP Status Policy:** [run 51989603016](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603016) — completed **success**. Raw job log retrieved: focused policy suite **155 passed**; full deterministic regression **465 passed, 27 skipped**.
  - [Regression HTML artifact 17927647769](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603016/artifacts/17927647769)
- **A0c Source Provenance Gate:** [run 51989603026](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603026) — completed **success**. Raw job log retrieved: focused provenance suite **18 passed**; full deterministic regression **465 passed, 27 skipped**.
  - [Regression HTML artifact 17928256249](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603026/artifacts/17928256249)
- **Evidence distinction:** the three check-run conclusions and the raw test totals above are supported by retrieved GitHub Actions job logs; they are not inferred from the green check-run badges alone. The 27 skipped tests in each full regression are opt-in live-provider tests and are **not passes**; these runs do not prove continuous live-provider connectivity.
- **Scope qualification:** these runs validate the code at PR head `84bf1815`. This ledger entry is a subsequent documentation-only evidence record; it does not retroactively change the tested code tree. The resulting ledger commit must receive its own A0a governance/integrity check before H-01 is recommended for final acceptance.
