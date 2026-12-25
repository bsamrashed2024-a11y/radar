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


## EIA energy coverage expansion

The EIA adapter uses explicit, allowlisted legacy series IDs through the official API v2 `/seriesid/{id}` compatibility route. API access requires a free registered EIA key; EIA also publishes keyless bulk downloads. Current weekly instruments are:

| Instrument | EIA series | Unit | Frequency |
|---|---|---|---|
| US commercial crude inventories | `PET.WCESTUS1.W` | thousand barrels | weekly |
| US gasoline stocks | `PET.WGTSTUS1.W` | thousand barrels | weekly |
| US distillate stocks | `PET.WDISTUS1.W` | thousand barrels | weekly |
| US crude field production | `PET.WCRFPUS2.W` | thousand barrels/day | weekly |
| Lower 48 working natural-gas storage | `NG.NW2_EPG0_SWO_R48_BCF.W` | billion cubic feet | weekly |

All new weekly instruments are marked PARTIAL with a seven-day expected observation cadence. This is U.S.-centric energy coverage, not global energy coverage. Additional regions, refined products, LNG flows, electricity, coal and renewable generation require separate validated mappings.

Official references:
- EIA API v2 documentation: https://www.eia.gov/opendata/documentation.php
- EIA API free registration and bulk downloads: https://www.eia.gov/developer/
- Gasoline stocks: https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=W&n=PET&s=WGTSTUS1
- Distillate stocks: https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=W&n=PET&s=WDISTUS1
- Crude production: https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=W&n=PET&s=WCRFPUS2
- Natural-gas storage API dashboard: https://www.eia.gov/opendata/browser/natural-gas/stor/wkly


## EIA daily spot energy prices

The same explicit EIA v2 compatibility adapter also supports these daily spot-price series. They are daily observations, not intraday quotes:

| Instrument | EIA series | Unit | Frequency |
|---|---|---|---|
| WTI Cushing spot | `PET.RWTC.D` | USD/barrel | daily |
| Europe Brent spot | `PET.RBRTE.D` | USD/barrel | daily |
| Henry Hub natural-gas spot | `NG.RNGWHHD.D` | USD/MMBtu | daily |

These instruments are `spot` / `price` records, with 86,400 seconds expected daily cadence and PARTIAL coverage. They are stored under macro-data category `other`, not misclassified as production or inventory.

Official references:
- EIA petroleum dashboard documents WTI and Brent daily spot series: https://www.eia.gov/opendata/petroleum_dashboard.php
- EIA Henry Hub series chart: https://www.eia.gov/opendata/v1/embed.php?series_id=NG.RNGWHHD.D&type=chart
