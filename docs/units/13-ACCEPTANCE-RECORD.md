# Unit 13 — Timeframes and Candle Normalization Acceptance Record

**Status: PENDING INDEPENDENT REVIEW — NOT ACCEPTED**

## Scope
Provider-neutral canonical UTC timeframe registry and strict candle validation. Canonical periods: 1m, 5m, 15m, 30m, 1h, 4h, 6h, 12h, 1d, 1w and 1M. The 10m period is derived only.

## Implementation boundary
- Fixed periods align to UTC boundaries; weekly periods align to Monday UTC and monthly periods to calendar month boundaries.
- CLOSED candles are rejected before their interval end; OPEN candles remain observable but are not eligible for indicator calculations or derived output.
- A 10m candle requires exactly two consecutive, valid, CLOSED native 5m parents with matching instrument/source identity, and evaluation at/after the complete 10m interval end.
- Missing/invalid parents preserve a GAP; incompatible volume semantics produce PARTIAL with volume unavailable.
- Parent IDs and derivation version are retained. No native 10m capability is implied.

## Evidence
- Code: `backend/radar/analytics/timeframes.py`
- Tests: `backend/tests/test_unit_13_timeframes.py`
- Exact-head CI evidence previously recorded on code head `27ba3ca086c775b122fc7810d811e665b08560d4`: A0a/A0b/A0c all SUCCESS, each full deterministic regression 798 passed, 27 skipped, 1 warning. Unit 04 workflow SUCCESS. Artifacts are listed in `docs/ACCEPTANCE-MATRIX.md`.
- Documentation-only ledger/record commits followed the tested code head; rerun exact-head CI on the final PR head before acceptance.

## Open gates
1. Independent review of alignment, UTC/calendar edge cases, parent validation, gaps, volume semantics and lineage is outstanding.
2. Per-venue native timeframe capability and any production data freshness are outside this domain-only slice and remain unverified.
3. The 27 optional live-market tests are skipped/UNVERIFIED; no continuous LIVE claim is made.

## Decision
**NOT ACCEPTED / NO-GO** until an independent reviewer records findings, any required fixes are applied, fresh exact-head CI succeeds, and the owner/acceptance process is completed. CI success alone is not acceptance.
