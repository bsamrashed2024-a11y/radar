const messages = {
  ar: {
    languageButton: "English", brandName: "بسّام العريقي", navHome: "الرئيسية", navCoin: "عملة", navAlerts: "التنبيهات", navAI: "المساعد", navLegal: "معلومات",
    loading: "جارٍ التحميل…", brandVersion: "بسّام العريقي · v0.1.0", sourceLink: "المصدر",
    sourcePending: "مصادر التحليل قيد الربط", askAI: "اسأل Radar AI", askAISub: "مساعد تحليلي مرتبط بالأدلة — قيد البناء",
    metalsTitle: "أسعار المعادن — تحديث دوري", connecting: "جارٍ الاتصال", metalsIntro: "أسعار السوق بالدولار الأمريكي بتحديث دوري، وليست أسعار العقود الآجلة.",
    loadingPrices: "جارٍ جلب الأسعار من المصدر…", metalsUpdated: "لم يصل تحديث بعد", metalsDisclaimer: "تُحدّث الواجهة دوريًا. قد يتأخر التشغيل المجدول؛ تُخفى اللقطة بعد تجاوز حد الحداثة. هذا تحديث دوري وليس بثًا لحظيًا، وقد تختلف الأسعار عن أسعار التجار المحلية.",
    marketStatus: "حالة السوق", showAll: "عرض الكل", analysisIncomplete: "بيانات التحليل لم تكتمل بعد", marketClassificationPending: "سيظهر تصنيف السوق بعد تفعيل محركات التحليل.",
    topOpportunities: "أهم الفرص", noCalculatedOpportunities: "لا توجد فرص محسوبة", discoveryPending: "محرك الاكتشاف قيد البناء.",
    whaleLiquidityAlerts: "تنبيهات الحيتان والسيولة", noAlerts: "لا توجد تنبيهات", alertsAppearWhenReady: "سيظهر المحتوى بعد تفعيل محركاته.",
    importantNews: "الأخبار المهمة", newsSourcesPending: "مصادر الأخبار قيد الربط", noUnverifiedNews: "لن نعرض أخبارًا غير موثقة.",
    coinAnalysis: "تحليل عملة", coinPage: "صفحة تحليل العملة", chooseCoin: "اختر عملة من قائمة الفرص عند تفعيل الوحدة 18.",
    coinFields: "ستظهر: السعر، درجة الرادار، الرسم البياني، المؤشرات، الحيتان، الأخبار، الأهداف، ومستوى الإبطال.",
    noEstimatedNumbers: "لن تُعرض أرقام أو نسب تقديرية قبل أن تُختبر وتُعاير — حسب المواصفات المقفلة.",
    alertsOpportunities: "التنبيهات والفرص", building: "قيد البناء", alertTypes: "أنواع التنبيهات المعتمدة (11)",
    alertTypeList: "🚀 فرصة انفجار سعري<br>🐋 دخول الحيتان · 🔴 خروج الحيتان<br>📈 اختراق مقاومة · 💰 دخول السيولة<br>⚠️ احتمال انهيار<br>🐂 سيطرة الثيران · 🐻 سيطرة الدببة<br>📰 خبر مؤثر · 🔥 عملة جديدة · ⏳ فرصة انتهت",
    alertActivation: "هذه القائمة معتمدة في المواصفات. التفعيل الفعلي في الوحدة 23.",
    aiBuildingTitle: "المساعد الذكي سيُفعّل في الوحدة 22", aiDescription: "سيكون حوارًا حقيقيًا مرتبطًا بمحركات الرادار، يشرح الأدلة ويعترف بنقص البيانات.",
    aiNoFake: "لن يعرض ردودًا جاهزة على أنها ذكاء اصطناعي. إذا لم تتوفر خدمة مجانية، سيظهر ذلك بصراحة.",
    legalTitle: "الإخلاء والمصادر والخصوصية", legalInfo: "معلومات الاستخدام", disclaimerTitle: "إخلاء المسؤولية",
    disclaimer1: "Radar أداة معلوماتية وتحليلية فقط، وليست نصيحة مالية أو استثمارية، ولا توصية بشراء أو بيع أو الاحتفاظ بأي أصل. القرار المالي ومخاطره مسؤولية المستخدم وحده.",
    disclaimer2: "قد تكون البيانات متأخرة أو جزئية أو غير متاحة أو غير مكتملة. لا يضمن التطبيق دقة البيانات أو اكتمالها أو استمرارها، ولا يدّعي البث اللحظي أو الأهلية الإنتاجية إلا إذا ظهر دليل مستقل واضح على ذلك.",
    disclaimer3: "أي مؤشر أو تصنيف أو تحليل آلي لا يلغي مخاطر السوق، ولا ينبغي استخدامه وحده لاتخاذ قرار مالي.",
    sourcesTitle: "المصادر وحدود الاستخدام", sourceMetals: "أسعار المعادن: Gold API — تعرض كلقطة دورية مع وقت تحديث المصدر، وليست بثًا لحظيًا.",
    sourceLiquidity: "السيولة: نطاق محدود من ملفات Binance وBybit وOKX الفورية؛ لا يعني ذلك تغطية كل الأسواق أو استمرار الاتصال.",
    sourceDerivatives: "المشتقات: نطاق Binance USD-M المحدود؛ تُحفظ دلالات المصدر والوحدات ولا تُستنتج مقاييس غير متاحة.",
    sourceMacro: "البيانات الاقتصادية: FRED وEIA عند تهيئة المصدر المجاني وتوفر البيانات؛ لا تُعرض القيم غير المتاحة كأنها موجودة.",
    sourceLimits: "نلتزم بحدود الوصول وشروط كل مصدر، ولا نتجاوز الحظر أو قيود الوصول أو أنظمة الدفع. حالة البيانات ومصدرها وحداثتها هي المرجع، لا مجرد ظهور رقم في الواجهة.",
    privacyTitle: "الخصوصية", privacy1: "النطاق الحالي لا يتضمن حسابات مستخدمين أو ملفات شخصية أو مزامنة شخصية بين الأجهزة. لا يطلب Radar الاسم أو البريد أو بيانات الدفع، ولا يقصد جمع بيانات تعريفية للمستخدم.",
    privacy2: "يتصل المتصفح بمصادر خارجية لازمة لعرض التطبيق والبيانات، ومنها مزود الخطوط Cairo ومزودو بيانات السوق والاقتصاد. قد تتلقى تلك الجهات عنوان IP وبيانات الاتصال التقنية المعتادة عند تقديم الطلب، وتخضع هذه المعالجة لسياسات تلك الجهات.",
    privacy3: "لا تُرسل مفاتيح المصادر أو أسرار الخادم إلى واجهة المستخدم. لا تضع أي مفتاح خاص أو كلمة مرور في إعدادات المتصفح أو ملفات الواجهة.",
    lastUpdated: "آخر تحديث: 2026-12-30 · النطاق الحالي: تطبيق معلوماتي محدود، دون حسابات مستخدمين.",
    staleHidden: "السعر قديم — مخفي", priceUnavailable: "السعر غير متاح أو تجاوز حد الحداثة", scheduledSnapshot: "لقطة مجدولة", fromSource: "من المصدر",
    seconds: "ثانية", minutes: "دقيقة", dataAge: "عمر البيانات", sourceUpdated: "تحديث المصدر", checkingPrices: "جارٍ التحقق من الأسعار",
    pricesUnavailable: "الأسعار غير متاحة", scheduledViaGitHub: "تحديث مجدول عبر GitHub", pricesUpdated: "الأسعار محدثة من المصدر",
    noData: "لا توجد بيانات", snapshotCreated: "إنشاء اللقطة", updateFailed: "تعذر تحديث الأسعار", fetchFailed: "تعذر جلب بيانات حديثة",
    gold: "الذهب", silver: "الفضة", platinum: "البلاتين", palladium: "البلاديوم", copper: "النحاس",
    ounce: "دولار / أونصة تروي", pound: "دولار / رطل"
  },
  en: {
    languageButton: "العربية", brandName: "Bsam Alaryqy", navHome: "Home", navCoin: "Coin", navAlerts: "Alerts", navAI: "Ask AI", navLegal: "Info",
    loading: "Loading…", brandVersion: "Bsam Alaryqy · v0.1.0", sourceLink: "Source",
    sourcePending: "Analysis sources are being connected", askAI: "Ask Radar AI", askAISub: "Evidence-linked analysis assistant — in development",
    metalsTitle: "Metal prices — periodic updates", connecting: "Connecting", metalsIntro: "Periodic USD market quotes, not futures contract prices.",
    loadingPrices: "Fetching prices from the source…", metalsUpdated: "No update received yet", metalsDisclaimer: "The interface refreshes periodically. Scheduled runs may be delayed; snapshots are hidden after their freshness limit. This is periodic updating, not a real-time stream, and prices may differ from local dealers.",
    marketStatus: "Market status", showAll: "View all", analysisIncomplete: "Analysis data is not complete yet", marketClassificationPending: "Market classification will appear when the analysis engines are enabled.",
    topOpportunities: "Top opportunities", noCalculatedOpportunities: "No calculated opportunities", discoveryPending: "The discovery engine is in development.",
    whaleLiquidityAlerts: "Whale and liquidity alerts", noAlerts: "No alerts", alertsAppearWhenReady: "Content will appear when its engines are enabled.",
    importantNews: "Important news", newsSourcesPending: "News sources are being connected", noUnverifiedNews: "Unverified news will not be displayed.",
    coinAnalysis: "Coin analysis", coinPage: "Coin analysis page", chooseCoin: "Choose a coin from the opportunities list when Unit 18 is enabled.",
    coinFields: "Will show: price, Radar score, chart, indicators, whales, news, targets and invalidation level.",
    noEstimatedNumbers: "No estimated figures or percentages will be shown before they are tested and calibrated, as required by the locked specification.",
    alertsOpportunities: "Alerts and opportunities", building: "In development", alertTypes: "Approved alert types (11)",
    alertTypeList: "🚀 Price expansion opportunity<br>🐋 Whale inflow · 🔴 Whale outflow<br>📈 Resistance breakout · 💰 Liquidity inflow<br>⚠️ Possible collapse<br>🐂 Bull dominance · 🐻 Bear dominance<br>📰 Material news · 🔥 New listing · ⏳ Opportunity expired",
    alertActivation: "This list is approved in the specification. Runtime activation belongs to Unit 23.",
    aiBuildingTitle: "The AI assistant is planned for Unit 22", aiDescription: "It will be a real conversation connected to Radar engines, explaining evidence and acknowledging missing data.",
    aiNoFake: "Prewritten replies will not be presented as AI. If no free service is available, that will be stated clearly.",
    legalTitle: "Disclosures, sources and privacy", legalInfo: "Usage information", disclaimerTitle: "Disclaimer",
    disclaimer1: "Radar is an informational and analytical tool only. It is not financial or investment advice, nor a recommendation to buy, sell or hold any asset. Financial decisions and their risks remain solely with the user.",
    disclaimer2: "Data may be delayed, partial, unavailable or incomplete. The app does not guarantee accuracy, completeness or continuity, and does not claim real-time streaming or production readiness without clear independent evidence.",
    disclaimer3: "No indicator, classification or automated analysis removes market risk or should be used alone to make a financial decision.",
    sourcesTitle: "Sources and usage limits", sourceMetals: "Metal prices: Gold API — shown as periodic snapshots with source update times, not as a real-time stream.",
    sourceLiquidity: "Liquidity: limited spot coverage from Binance, Bybit and OKX files; this does not mean all markets are covered or connectivity is continuous.",
    sourceDerivatives: "Derivatives: limited Binance USD-M coverage; source semantics and units are preserved, and unavailable metrics are not inferred.",
    sourceMacro: "Economic data: FRED and EIA when the free source is configured and data is available; unavailable values are never fabricated.",
    sourceLimits: "We respect each source's access limits and terms, and do not bypass restrictions or paywalls. Data status, source and freshness matter more than a number merely appearing in the interface.",
    privacyTitle: "Privacy", privacy1: "The current scope has no user accounts, profiles or personal cross-device sync. Radar does not ask for a name, email or payment details and is not intended to collect identifying user data.",
    privacy2: "The browser connects to external services needed to display the app and data, including Cairo font hosting and market/economic data providers. Those providers may receive IP address and ordinary technical request data under their own policies.",
    privacy3: "Provider keys and server secrets are never sent to the user interface. Do not place private keys or passwords in browser settings or frontend files.",
    lastUpdated: "Last updated: 2026-12-30 · Current scope: limited informational app, without user accounts.",
    staleHidden: "Quote is stale — hidden", priceUnavailable: "Price unavailable or beyond freshness limit", scheduledSnapshot: "Scheduled snapshot", fromSource: "From source",
    seconds: "sec", minutes: "min", dataAge: "data age", sourceUpdated: "Source updated", checkingPrices: "Checking prices",
    pricesUnavailable: "Prices unavailable", scheduledViaGitHub: "Scheduled GitHub update", pricesUpdated: "Prices updated from source",
    noData: "No data", snapshotCreated: "Snapshot generated", updateFailed: "Price update failed", fetchFailed: "Could not fetch fresh data",
    gold: "Gold", silver: "Silver", platinum: "Platinum", palladium: "Palladium", copper: "Copper",
    ounce: "USD / troy ounce", pound: "USD / lb"
  }
};

let locale = (() => {
  try { return localStorage.getItem("radar.locale") === "en" ? "en" : "ar"; }
  catch { return "ar"; }
})();

export function t(key) {
  return messages[locale][key] ?? messages.ar[key] ?? key;
}

export function getLocale() { return locale; }

export function applyLocale() {
  document.documentElement.lang = locale;
  document.documentElement.dir = locale === "ar" ? "rtl" : "ltr";
}

export function setLocale(next) {
  if (next !== "ar" && next !== "en") return;
  if (next === locale) return;
  locale = next;
  try { localStorage.setItem("radar.locale", locale); } catch { /* storage may be unavailable */ }
  applyLocale();
  window.dispatchEvent(new CustomEvent("radar:locale-change"));
}
