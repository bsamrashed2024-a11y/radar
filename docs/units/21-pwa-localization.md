# Unit 21 — PWA Interface and Full Localization

**Batch:** B07 (paired with Units 22 and 23)  
**Specification:** DRAFT BASELINE — READ-CONTRACT DEPENDENCY GATED  
**Implementation:** PARTIAL AR/EN CORE VIEWS + RTL/LTR TOGGLE — PR #127 — NOT ACCEPTED  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## Purpose
Deliver a mobile-first installable PWA that makes Radar understandable and navigable without overwhelming the user. The phone is primarily the display, notification and Radar AI query client; heavy collection and analysis remain in the backend.

## Visual and product identity
Preserve the approved Radar identity and registered logo/animation assets. Design tokens: dark background #0A0F1E, neon green #00FF88, gold #FFD700, white text, Cairo font. Do not replace registered assets or invent a new identity. Every major card/button must lead to a useful detail screen or a clearly disabled state with a reason.

## Localization
- Arabic is the default language with full RTL layout; English is fully supported with LTR.
- Language switching is immediate and consistent across every screen, modal, form, validation error, status, empty state, alert, tooltip, accessibility label and date/number display.
- No mixed-language strings, untranslated fallback keys or direction leakage.
- Locale controls number/date/time formatting while preserving canonical machine values.
- User-entered text and symbols retain their original content; layout direction must not corrupt addresses, hashes, tickers or URLs.
- Cairo is the Arabic font; provide safe fallbacks without layout breakage.

## Navigation and screens
Keep navigation simple and mobile-first. The home screen exposes Radar status, instrument discovery/full universe, market state and transparent source/data freshness. Every coin/instrument card opens a detail view. Detail views expose the source, timestamp, timeframe, indicators, liquidity/derivatives/on-chain/news context only when accepted and available. Include the contextual “اسأل الرادار” entry point and alerts inbox/preferences.

Do not hide the full universe behind a fixed top-N list. Pagination, filters and category views must disclose coverage and exclusions. Unsupported modules remain visibly ADAPTER_REQUIRED/UNVERIFIED rather than showing empty fabricated cards.

## Data truth and status
Display application status, backend status, market-data status, AI provider status and Radar AI status separately. Show source timestamp, received time, data state, freshness and coverage limitations. Never display invented “Live” or static “last updated” claims. Offline cached observations must be visibly marked with their original timestamps and stale/offline state; never present cached values as current.

## PWA/offline behavior
Use a versioned manifest and service worker. Cache static shell/assets safely. Cache data only under explicit freshness and privacy policy; never cache secrets or imply stale data is live. Handle install/update, offline, reconnect and partial sync states. Do not promise background refresh/push until tested on supported browsers/devices.

## Accessibility and resilience
Touch targets, contrast, keyboard navigation, screen-reader labels, focus management, reduced motion and error recovery are mandatory. Preserve useful navigation under slow networks and small screens. Do not let haptics or animation be the only feedback.

## Integration boundary
Consume stable, versioned read-only API contracts. UI cannot calculate authoritative market metrics from arbitrary client-side data, mutate source truth, place trades or bypass backend validation. All unavailable modules show explicit state and reason.

## Required tests
Arabic RTL and English LTR for every route; full string coverage; no mixed language; symbol/hash/address direction; date/number locale; deep links and navigation; all cards/buttons; small-screen layouts; keyboard/screen reader; offline cache freshness; stale-value labels; service-worker update; reconnect; API errors/partial responses; no fake live/last-updated text; PWA install checks on supported devices.

## Definition of Ready and acceptance
The visual shell can be designed in parallel, but live module integration requires accepted backend read contracts. Unit 21 remains PENDING until all screens/navigation, full localization, accessibility, offline truth, device tests and exact-head package/full regression pass, followed by owner acceptance.


## Integrated runtime increment — 2027-01-01

PR #127 adds `frontend/js/i18n.js` with Arabic and English dictionaries, persisted locale selection, document `lang`/`dir` application and an immediate language-change event. The router renders an accessible language toggle and localized navigation. Core home, coin, alerts, Radar AI, legal/privacy and metals views now use translated strings; the metal status/freshness labels and date locale also follow the selected language. Navigation is adjusted to five routes and a visible keyboard focus treatment is added.

This is a core-view localization slice, not complete Unit 21. Remaining: audit every dynamic/error/status string and accessibility label, localize all views/modals/forms and number/date formats, verify no language mixing on every route, expand crypto universe/detail screens, accessibility/screen-reader review, offline/service-worker truth and install/device testing. Backend live read contracts are still incomplete.
