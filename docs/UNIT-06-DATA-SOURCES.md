# Unit 06 — External data-source limits and attribution

## Goldprice.dev spot metals

- Endpoint: `GET https://api.goldprice.dev/v1/prices?symbol={BASE}-USD-SPOT`.
- Supported spot symbols documented by the provider: XAU, XAG, XPT, XPD and HG.
- Free/keyless quotes are delayed by 15 minutes; the free tier is not a streaming feed.
- Keyless limits: 10 requests/minute and 100 requests/hour per IP. A free key provides 5,000 requests/month and 10 requests/minute.
- Public display on the free plan requires a visible link to `https://goldprice.dev` near the displayed prices.
- The adapter must mark every quote non-realtime, retain the provider timestamp and received timestamp separately, reject stale/malformed/wrong-contract data, and never treat a futures contract as spot.
- This source is an optional third-party free-tier adapter, not an exchange, official benchmark, guaranteed-uptime feed, or settlement-grade reference.
- No API key is required for the current adapter. Do not configure or purchase a paid tier without explicit owner approval.

Provider documentation:
- https://goldprice.dev/docs/endpoints/prices
- https://goldprice.dev/free-plan-limits

## Existing macro and energy adapters

- FRED/ALFRED requires a registered API key; vintage intervals must be retained to prevent look-ahead leakage.
- EIA API is free with registration; bulk downloads are available without an API key.
- The current EIA mapping in this branch remains limited to `PET.WCESTUS1.W` (US commercial crude inventories). Do not claim broad energy coverage until each additional series has an exact validated route, unit, frequency and source timestamp.
- Missing credentials or unavailable sources remain UNVERIFIED / PARTIAL, never PASS or LIVE.
