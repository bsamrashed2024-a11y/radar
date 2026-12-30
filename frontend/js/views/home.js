export function renderHome() {
  return `
    <div class="app-shell">
      <header class="topbar">
        <div class="brand">
          <div class="brand-icon">📡</div>
          <div class="brand-text">
            <h1>Radar</h1>
            <div class="ver">Bsam Rashd ALAreeqi · v0.1.0</div>
          </div>
        </div>
        <span class="status-badge offline">مصادر التحليل قيد الربط</span>
      </header>

      <button class="cta" data-route="/radar-ai">
        <span class="ico">🤖</span>
        <div class="txt">
          <strong>اسأل Radar AI</strong>
          <span>حوار تحليلي حقيقي — قيد البناء (الوحدة 22)</span>
        </div>
      </button>

      <section class="card metals-card" aria-labelledby="metals-title">
        <div class="card-head">
          <h2 id="metals-title">أسعار المعادن — تحديث دوري</h2>
          <span id="metals-status" class="status-badge pending" role="status" aria-live="polite" aria-atomic="true">جارٍ الاتصال</span>
        </div>
        <p class="metals-intro">أسعار السوق بالدولار الأمريكي بتحديث دوري، وليست أسعار العقود الآجلة.</p>
        <div id="metals-grid" class="metals-grid">
          <div class="empty metals-loading">جارٍ جلب الأسعار من المصدر…</div>
        </div>
        <div class="metals-footer">
          <span>المصدر: <a href="https://gold-api.com" target="_blank" rel="noopener noreferrer">Gold API</a></span>
          <span id="metals-updated">لم يصل تحديث بعد</span>
        </div>
        <p class="metals-disclaimer">تُحدّث الواجهة كل خمس دقائق عبر GitHub Actions عند تعذّر الاتصال بخادم Radar. قد يتأخر التشغيل المجدول؛ تُخفى اللقطة بعد 6 دقائق من إنشائها أو إذا كانت بيانات المصدر أقدم من 6 دقائق. هذا تحديث دوري وليس بثًا لحظيًا، وقد تختلف الأسعار عن أسعار التجار المحلية.</p>
      </section>

      <section class="card">
        <div class="card-head"><h2>حالة السوق</h2>
          <button class="more" data-route="/coin">عرض الكل</button>
        </div>
        <div class="empty">
          <strong>بيانات التحليل لم تكتمل بعد</strong>
          سيظهر تصنيف السوق بعد تفعيل محركات التحليل.
        </div>
      </section>

      <section class="card">
        <div class="card-head"><h2>أهم الفرص</h2>
          <button class="more" data-route="/alerts">عرض الكل</button>
        </div>
        <div class="empty">
          <strong>لا توجد فرص محسوبة</strong>
          محرك الاكتشاف قيد البناء.
        </div>
      </section>

      <section class="card">
        <div class="card-head"><h2>تنبيهات الحيتان والسيولة</h2></div>
        <div class="empty"><strong>لا توجد تنبيهات</strong>سيظهر المحتوى بعد تفعيل محركاته.</div>
      </section>

      <section class="card">
        <div class="card-head"><h2>الأخبار المهمة</h2></div>
        <div class="empty"><strong>مصادر الأخبار قيد الربط</strong>لن نعرض أخبارًا غير موثقة.</div>
      </section>
    </div>
  `;
}
