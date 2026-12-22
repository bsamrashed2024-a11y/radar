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
        <span class="status-badge offline">المصادر غير مربوطة</span>
      </header>

      <button class="cta" data-route="/radar-ai">
        <span class="ico">🤖</span>
        <div class="txt">
          <strong>اسأل Radar AI</strong>
          <span>حوار تحليلي حقيقي — قيد البناء (الوحدة 22)</span>
        </div>
      </button>

      <section class="card">
        <div class="card-head"><h2>حالة السوق</h2>
          <button class="more" data-route="/coin">عرض الكل</button>
        </div>
        <div class="empty">
          <strong>لم يتم ربط مصادر السوق بعد</strong>
          سيظهر التصنيف (صاعد / هابط / عرضي) هنا بعد <code>الوحدة 6</code>
        </div>
      </section>

      <section class="card">
        <div class="card-head"><h2>أهم الفرص</h2>
          <button class="more" data-route="/alerts">عرض الكل</button>
        </div>
        <div class="empty">
          <strong>لا توجد فرص محسوبة</strong>
          محرك الاكتشاف يعمل بعد <code>الوحدة 18</code>
        </div>
      </section>

      <section class="card">
        <div class="card-head"><h2>تنبيهات الحيتان والسيولة</h2></div>
        <div class="empty">
          <strong>لا توجد تنبيهات</strong>
          نظام التنبيهات يعمل بعد <code>الوحدة 23</code>
        </div>
      </section>

      <section class="card">
        <div class="card-head"><h2>الأخبار المهمة</h2></div>
        <div class="empty">
          <strong>لا مصادر أخبار مربوطة</strong>
          نظام الأخبار يعمل بعد <code>الوحدة 15</code>
        </div>
      </section>
    </div>
  `;
}
