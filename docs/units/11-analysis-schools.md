# Unit 11 — Analysis Schools

**Batch:** B04 (paired with Unit 12 — Strategy Engine)  
**Specification status:** DRAFT — OWNER / TECHNICAL REVIEW REQUIRED  
**Implementation status:** NOT STARTED — NO ACCEPTANCE  
**Dependencies:** Units 10 and 13 are ACCEPTED — LIMITED SCOPE; consume only their documented deterministic closed-candle/timeframe contracts. Units 03–06 source/provenance contracts remain mandatory, and no unsupported LIVE/API/UI capability may be inferred.  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST STUDENT MODE.

## 1. Purpose and boundary

Provide a versioned catalogue of reproducible analytical schools and methods. A school is an explicit, inspectable interpretation framework over validated evidence; it is not an autonomous source, a price feed, a guarantee, or a trade instruction.

The registry must support the product target of at least **50 distinct schools/method families**. Catalogue breadth must not be represented as 50 independently validated predictive models. Each entry carries its own evidence requirements, rule version, output state and limitations.

Unit 11 does not collect market data, infer missing values, execute trades, calculate portfolio sizing, or publish calibrated probabilities. It consumes validated candles, indicators and source-quality metadata from upstream units.

## 2. Required school record

Every school definition must be immutable/versioned and include:
- stable `school_id`, display name, family/category, semantic version and enabled/deprecated state;
- rule expression or deterministic evaluator identifier, parameters and parameter-schema version;
- required inputs by indicator ID, timeframe, market type, candle-closed requirement and minimum history;
- input provenance references, source timestamps, received/evaluation timestamps, origin, data state, freshness/completeness and quality state;
- warm-up and reset behavior across gaps, missing values, symbol changes and timeframe changes;
- output schema: `READY`, `INSUFFICIENT_HISTORY`, `UNVERIFIED`, `STALE`, `CONFLICTED`, `NOT_APPLICABLE`, or `ERROR`;
- explainability payload naming every rule evaluated, observed value, threshold, result and reason;
- explicit limitations, invalidation conditions and test vectors.

Unknown or invalid input must fail closed; it must never be silently converted to zero, neutral, bullish or bearish.

## 3. Catalogue coverage

The catalogue is expected to cover multiple independent families, including:
1. trend and trend-strength;
2. momentum and rate-of-change;
3. volatility and range expansion;
4. support/resistance and price structure;
5. volume and participation;
6. market breadth and relative strength;
7. mean reversion;
8. breakout and continuation;
9. multi-timeframe confluence;
10. market-regime classification;
11. candlestick/price-action pattern families;
12. market microstructure inputs only when upstream quality gates permit.

The catalogue must reach at least 50 separately versioned school/method definitions before product-wide completion. Similar parameter variants must not be counted as distinct schools merely to inflate the count. Each school must have a distinct rule contract and tests.

## 4. Determinism and temporal integrity

- Evaluate only closed candles unless a school explicitly declares an experimental intrabar mode; such mode must be disabled by default and visibly labelled.
- Every input must be available at the evaluation `as_of` time. No future candle, future revision, later event, or hindsight label may leak into the result.
- Align multi-timeframe inputs using Unit 13 canonical intervals and preserve the source candle IDs and formula versions.
- Reset state at data gaps according to the school contract; never bridge a gap silently.
- Decimal arithmetic is required for deterministic numeric thresholds where applicable.
- Results must be reproducible from the same immutable input snapshot and definition version.

## 5. Output contract

Each evaluation returns:
- school ID/version and evaluator version;
- instrument/market identity and timeframe;
- evaluation timestamp and exact evidence/input IDs;
- rule-by-rule findings with observed values, units and thresholds;
- final categorical interpretation only when all mandatory rules are evaluable;
- confidence state as a qualitative data-quality label, not an uncalibrated percentage;
- missing/contradictory evidence and limitations;
- stable result ID suitable for audit and downstream Unit 12 consumption.

Contradictory schools must remain separate findings. Unit 11 must not force a consensus or hide disagreement.

## 6. Negative tests

Required cases include: missing input, stale/future timestamp, open candle, mismatched instrument, mismatched timeframe, invalid unit, NaN/infinite value, insufficient warm-up, gap-crossing window, contradictory evidence, duplicate source evidence and a rule-definition version change. Tests must prove that unsupported input never becomes a valid directional output.

## 7. Acceptance gates

- Registry contains at least 50 genuinely distinct, versioned definitions.
- Every definition has machine-readable input/output contracts, explainability and deterministic fixtures.
- Formula/timeframe lineage is traceable to Units 10 and 13.
- Unit tests, negative tests, integration tests and full regression pass on the exact SHA.
- No numeric probability or performance claim without Unit 14 out-of-sample validation and Unit 19 calibration.
- No public API, UI, AI write tool or trade execution is implied by this specification.
- Acceptance remains separate from implementation and requires the project owner's explicit decision.

## 8. Unresolved owner decisions

Any school-specific thresholds, default timeframes, alert severity, retention, catalogue prioritization and user-configurable parameter bounds not already approved remain `OWNER_DECISION_REQUIRED`. Use conservative disabled/unverified defaults rather than inventing values.


## 9. Owner-defined school — Integrated Radar School

**Stable identity:** `owner.integrated_radar@1.0.0`  
**Purpose:** the project owner's comprehensive, evidence-led analytical school. It preserves the complete market picture and its disagreements; it is not a weighted buy/sell oracle.

### Evidence families
1. Price trend and structure.
2. Momentum.
3. Volatility and range expansion.
4. Volume and participation.
5. Support/resistance and market structure.
6. Liquidity, order book and microstructure.
7. Derivatives: open interest, funding, long/short positioning, liquidations and squeeze context.
8. On-chain activity and whales.
9. Tokenomics, supply, vesting/unlocks and concentration.
10. Sentiment, verified news and social/influencer claims.
11. Macro, regulation, rates, inflation and scheduled events.
12. Cross-market regime, correlations and market breadth.

The first six families are the minimum core for a READY integrated snapshot. The remaining families must be shown as READY, UNVERIFIED, MISSING, STALE, NOT_APPLICABLE, CONFLICTED or ERROR; they are never silently treated as neutral. Applicability must be explicit per instrument/market type.

### Challenges and integrity gates
The school preserves upstream challenge flags, including suspected wash trading, spoofing, source disagreement, thin liquidity, holder concentration, unlock proximity, extreme funding, open-interest divergence, unverified news, manipulation risk, chain anomalies, token-contract risk, exchange outage, clock skew, data gaps, unverified volume semantics, cross-market divergence, correlation breakdown, regulatory events and macro-event risk.

Integrity-critical flags (wash trading, spoofing, source conflict, manipulation risk, token-contract risk, exchange outage, clock skew, data gap and unverified volume semantics) block a READY result. Other flags remain visible as risk context and are not converted into a numeric penalty. Detection belongs to validated upstream modules; this school does not fabricate detection from absent inputs.

### Evidence and update rules
- Keep each family finding separate; never force contradictory evidence into consensus.
- Preserve evidence IDs, source IDs, market/timeframe identity, as-of time, freshness limit and source-correlation group.
- Sources sharing the same underlying feed/correlation group are not counted as independent confirmations.
- Future, stale, duplicate, mismatched, malformed or unsupported evidence fails closed.
- Candle-derived families must use closed candles and Unit 10/13 formula and candle lineage.
- No trade/price/OHLCV loss for stream speed: ingestion and persistence must preserve trade and candle integrity, use explicit per-type buffering/deduplication and drain safely on shutdown. A failed or timed-out drain is not a successful shutdown.
- Preserve source timestamp, receive timestamp and monotonic processing latency; flag suspected clock skew rather than silently normalizing away evidence.
- Volume kind and USD normalization must be explicit and verified before volume comparisons; unknown semantics remain unverified.
- Every rule, source adapter, threshold or schema change is versioned. Historical outputs are immutable; new versions append new results rather than rewriting history.
- Updates must record what changed, why, affected evidence families, compatibility impact, tests, exact commit and CI evidence in the append-only execution ledger.

### Output and limitations
The result is a qualitative state (READY/PARTIAL/BLOCKED/CONFLICTED/ERROR), family-by-family findings, evidence/source lineage, challenge flags, unavailable families and correlation groups. It does not output probabilities, guaranteed forecasts, buy/sell calls, position sizing or order execution. Any later scoring, alert severity or strategy linkage requires its own approved and validated unit gate.

This owner-defined school is a distinct framework, not a substitute for the required 50+ catalogue entries. Its current code is an evidence orchestration foundation; adapter wiring, source-specific challenge detectors, persistence, UI and full integration remain separate implementation gates.


### Implemented integration slice — Unit 10 indicators

The deterministic school rules have a read-only bridge to actual Unit 10 `IndicatorPoint` outputs and Unit 13 canonical CLOSED candles. EMA alignment requires EMA(9) and EMA(21); RSI, MACD, Bollinger and ATR consume their matching indicator points. Candle, market, timeframe and interval identity must match. Non-READY indicators and open candles block findings. The upstream Unit 11 evidence-eligibility gate remains mandatory; this bridge does not create data, persistence, APIs or UI.


### Additional implemented school rules

The current deterministic catalogue has eighteen rule IDs: EMA alignment, RSI regime, MACD state, Bollinger position, ATR regime, ADX trend strength, Stochastic regime, CCI regime, ROC direction, Williams %R regime, Keltner channel position, Ichimoku cloud position, Ichimoku conversion/base relationship, Stochastic RSI regime, MFI regime, Chaikin Money Flow sign, session VWAP position and volume participation versus its moving average. The seven added rules bind to actual Unit 10 indicator outputs and the Unit 13 CLOSED candle identity boundary; the volume-participation rule also uses the canonical candle's volume field. The 50+ catalogue gate remains open.


### 2026-12-31 — Additive catalogue expansion (51 registered rule IDs)

The registry now contains **51 distinct versioned rule IDs**: the original eighteen plus thirty-three additional methods across moving-average families, trend-following references, channel and pivot structure, Fibonacci zones, swing structure, momentum oscillators, volatility measures, volume/flow and market breadth. Each added method has an explicit required-value contract and deterministic categorical evaluator with recorded reasons and observed values.

Important capability boundary: the thirty-three additional rules currently evaluate supplied, validated values only. They are **not yet wired to Unit 10 indicator outputs**; calls through the Unit 10 bridge fail closed with `unit10_adapter_required_for_school` instead of incorrectly reusing a volume adapter. Unit 11's full acceptance remains open until the adapters, evidence definitions, per-method fixtures/negative tests, documentation review and owner acceptance are complete. Registry count is not a claim of 51 fully integrated or independently validated predictive models.


### 2026-12-31 — Rule interpretation edge-case hardening

- Made Fibonacci retracement-zone evaluation orientation-agnostic by comparing the two supplied levels as a bounded zone rather than assuming one trend orientation.
- Removed an unsupported inference that the absence of higher highs and higher lows necessarily proves a lower-high/lower-low sequence. The result now states only that neither higher swing condition was confirmed.
- Added regression tests for reversed Fibonacci level ordering and conservative swing interpretation.
- These corrections refine the 33 direct-value methods; they do not change the Unit 10 adapter limitation or Unit 11 acceptance state.


### 2026-12-31 — Additional Unit 10 adapter coverage

- Added direct read-only Unit 10 bridges for `trend.sma_alignment` using SMA(9)/SMA(21), `volatility.bollinger_width` using the registered Bollinger bands, and `volume.relative_volume` using the current canonical candle volume plus Unit 10 volume-SMA output.
- Added tests that calculate those real Unit 10 outputs from CLOSED test-fixture candles and verify the school bridge's observed values.
- Therefore, of the 33 added methods, three now have Unit 10 adapters and thirty remain explicitly adapter-required. The remaining methods continue to fail closed through the bridge.


### Historical baseline wording retained verbatim

The following original baseline lines are retained verbatim for additive-only audit traceability; the dated implementation notes above and below clarify their superseding status:

**Specification status:** DRAFT — OWNER / TECHNICAL REVIEW REQUIRED  
**Implementation status:** NOT STARTED — NO ACCEPTANCE


### Current status clarification — 2026-12-31

The historical header above is intentionally preserved verbatim to maintain the original baseline text. Current implementation progress is documented in the dated sections below: 51 unique rule IDs are registered; three of the 33 added rules have Unit 10 adapters; thirty remain adapter-required. The full Unit 11 is NOT ACCEPTED.

### Additive Unit 10 bridge expansion — DEMA and TEMA (2026-12-31)

- Added read-only `trend.dema_alignment` and `trend.tema_alignment` bridges using independently calculated Unit 10 fast/slow periods 9 and 21 plus the matching current CLOSED candle.
- The registry remains 51 rule IDs. Documented Unit 10 bridge coverage is now 23 rules total (18 original + 5 additions: SMA, Bollinger width, relative volume, DEMA, TEMA); 28 expansion rules remain adapter-required and fail closed.
- This does not make all 51 rules integrated, does not accept Unit 11, and does not authorize forecasts, probabilities, trading instructions or execution.


### Threshold governance correction — 2026-12-31

The relative-volatility school no longer embeds a fixed 2% classification boundary. Its evaluator now requires an explicit positive `relative_threshold` input, records it among observed values, and fails closed when it is missing or non-positive. The example value in tests is a fixture only, not an approved product default. Any production default or user-configurable bound remains `OWNER_DECISION_REQUIRED` under the threshold governance rule above.


### Fail-closed evaluator invocation — 2026-12-31

Both `evaluate_school_signal` and `evaluate_indicator_school` now default to `input_status="UNVERIFIED"`. A caller must explicitly provide the upstream evidence-gate result before a categorical finding can become READY. Direct unit-test fixtures explicitly pass READY as a test precondition; production integrations must pass the actual `evaluate_school_inputs` result and must not substitute a hard-coded READY value. Negative tests prove that omitting the gate result returns BLOCKED/UNAVAILABLE.


## المدرسة التحليلية الخاصة — BSAM ALARYQY

**الاسم المعتمد:** `BSAM ALARYQY` — «مدرسة بسّام العريقي التحليلية».  
**المعرّف البرمجي المقترح:** `bsam.alaryqy.school`  
**الإصدار التأسيسي:** `1.0.0`  
**الحالة:** تصميم/تنفيذ تأسيسي — غير مقبول بعد، ولا يملك سجل أداء تنبؤي مثبتًا حتى الآن.

هذه مدرسة مستقلة داخل Radar وليست مجرد إعادة تسمية للمدارس الـ51. تحتفظ بنتائج كل عائلة أدلة على حدة، وتكشف التعارضات بدل إخفائها أو التصويت عليها بطريقة مصطنعة. تستخدم حاليًا هيكل العائلات الاثنتي عشرة الموجود في `owner_school.py`:

1. اتجاه السعر.
2. الزخم.
3. التقلب.
4. الحجم والتدفق.
5. هيكل السوق.
6. السيولة والبنية الدقيقة للسوق.
7. المشتقات.
8. السلسلة والجهات الكبيرة (Whales).
9. اقتصاديات العملة والمعروض.
10. المعنويات والأخبار.
11. الاقتصاد الكلي والأحداث.
12. نظام السوق والترابط بين الأسواق.

### خصائص BSAM ALARYQY المطلوبة

- تحليل مستقل متعدد الطبقات، مع الاحتفاظ بنتيجة كل عائلة ومصدرها ووقت رصدها ومجموعة الارتباط التي تنتمي إليها.
- كشف التعارضات بين السعر والحجم والسيولة والمشتقات والأخبار، وإظهار أسباب التعارض بدل تحويلها إلى إجماع وهمي.
- كشف إشارات التلاعب المحتملة، ضعف السيولة، تضارب المصادر، التمويل المتطرف، انحراف الفائدة المفتوحة، مخاطر العقود، أحداث فتح القفل، وانقطاع البيانات؛ وتكون إشارات الحظر واضحة.
- تحليل متعدد الأطر الزمنية، مع احترام إغلاق الشمعة ومنع تسرب بيانات المستقبل.
- مخرجات قابلة للتفسير: الاتجاه/الحالة، الأدلة، الثقة في جودة البيانات لا احتمال الربح، التعارضات، مستوى الإبطال، وما الذي ينقص قبل إصدار نتيجة.
- حالات صريحة مثل `READY`, `PARTIAL`, `BLOCKED`, `CONFLICTED`, `STALE`, `UNVERIFIED`، مع `أدلة غير كافية` عند نقص الدليل.
- سجل تاريخي غير قابل للمحو لنتائج المدرسة وإصدارات قواعدها ومصادرها، حتى يمكن إعادة إنتاج كل نتيجة كما كانت وقت صدورها.
- وضع بحث واختبار تاريخي منفصل عن التشغيل؛ لا يخلط بيانات الاختبار أو المحاكاة مع الرصد الفعلي.

### التوقع الحقيقي وإثبات التفوق

هدف المالك هو أن تصبح BSAM ALARYQY من أقوى المناهج التحليلية، وأن تتفوق على المدارس الأخرى إذا أثبت الاختبار ذلك. هذا هدف بحثي وليس حقيقة مثبتة أو ضمانًا. لا نضع ترتيبًا أو نسبة دقة أو وعدًا بأنها «الأعلى» قبل اختبارات خارج العينة ومقارنة عادلة.

يلزم لإثبات الأداء:
- تعريف التوقع بدقة: الاتجاه/النتيجة، الأفق الزمني، سعر المرجع، وشروط تحقق الهدف أو الإبطال.
- اختبارات زمنية walk-forward وout-of-sample، مع فصل بيانات التدريب والتحقق والاختبار ومنع look-ahead وsurvivorship bias.
- مقارنة على نفس العملات والفترات والأطر الزمنية مع خطوط أساس بسيطة وكل مدرسة/استراتيجية مقارنة، وبنفس الرسوم والانزلاق والسيولة.
- قياس الدقة المتوازنة وprecision/recall عند ملاءمتها، Brier/log loss ومعايرة الاحتمالات إذا أصدرت احتمالات، إضافة إلى العائد المعدل بالمخاطر والسحب الأقصى ومعدل دوران المحفظة وتكاليف التنفيذ في المحاكاة.
- نشر حجم العينة وفواصل عدم اليقين والنتائج حسب النظام السوقي، لا المتوسط العام فقط.
- تسجيل الإخفاقات والتراجعات وإصدارات القواعد. إذا لم تتفوق إحصائيًا أو كانت الأدلة غير كافية، تعرض ذلك بصراحة ولا تنتقي أفضل فترة.

لا يجوز وصف توقع بأنه حقيقي أو أعلى من غيره إلا بعد اجتياز بوابات التحقق والاختبار المستقل المحددة في الوحدات 14 و19 وما يلزم من وحدات البيانات. ولا يجوز استخدام درجات أو احتمالات غير معايرة.

### فصل الاسم عن حالة القبول

تسمية المدرسة `BSAM ALARYQY` قرار مالك معتمد. أما اكتمال تنفيذها وقبولها وإثبات تفوقها فهي حالات مستقلة لا تنتج تلقائيًا عن اعتماد الاسم. يبقى `owner.integrated_radar` المعرّف البرمجي الحالي للتوافق حتى ينفذ تغيير معرف إضافي موثق واختبار توافق؛ لا يكسر أي سجل أو مستهلك سابق.
