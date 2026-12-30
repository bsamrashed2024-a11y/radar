# ADR-0003 — B01 Operating Thresholds and Explicit Exclusions

- **Status:** PROPOSED — OWNER DECISION REQUIRED
- **Date:** 2026-12-30
- **Authority:** repository owner only.
- **Rule:** No value below becomes effective until the owner fills it and changes
  Status to APPROVED. Until then every item remains fail-closed.

| ID | Item | Approved value | Disposition |
|---|---|---|---|
| TH-01 | Production freshness window | `OWNER_DECISION_REQUIRED` | DISABLED in limited scope; freshness remains UNASSESSED |
| TH-02 | Clock-skew tolerance | `OWNER_DECISION_REQUIRED` | reject naive/future timestamps; no permissive fallback |
| TH-03 | Retention / compaction | `OWNER_DECISION_REQUIRED` | no automatic deletion |
| TH-04 | Resync/retry budget | `OWNER_DECISION_REQUIRED` | no production retry worker |
| TH-05 | Request/concurrency budget | `OWNER_DECISION_REQUIRED` | manual/workflow runs only |
| TH-06 | Continuity window | `OWNER_DECISION_REQUIRED` | no CONTINUOUS claim |
| TH-07 | Capability-evidence revalidation period | `OWNER_DECISION_REQUIRED` | no automatic promotion |
| TH-08 | Depth bands / slippage targets | `OWNER_DECISION_REQUIRED` | disabled (U07-OD-02/03) |
| TH-09 | Leverage/liquidation-risk formulas | `OWNER_DECISION_REQUIRED` | disabled (U08-OD-07) |

## Account and privacy scope

- Current scope is single-user, with no user accounts or personal profiles.
- Multi-user accounts and push alerts are not authorized by this ADR.
- Alert delivery requires a future Unit 23 decision and a separately reviewed privacy/security design.

## Hosting and backup

- No production FastAPI host is selected by this ADR.
- No production database host exists yet. Until one is selected, no scheduled server backup claim is made; local SQLite copies remain the owner's responsibility.
- GitHub Actions health artifacts are test evidence, not a backup of a user's live database.

## Approval record

- Approved by: `<owner>` on `<date>`
- Approved values: `<list TH-xx = value or DISABLED>`
