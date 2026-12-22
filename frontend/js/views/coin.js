export function renderCoin() {
  return `
    <div class="app-shell">
      <header class="topbar">
        <div class="brand"><div class="brand-text"><h1>تحليل عملة</h1></div></div>
      </header>

      <section class="card">
        <div class="empty">
          <strong>صفحة تحليل العملة</strong>
          اختر عملة من قائمة الفرص عند تفعيل <code>الوحدة 18</code>.
          <br>ستظهر: السعر، درجة الرادار، الرسم البياني، المؤشرات،
          الحيتان، الأخبار، الأهداف، ومستوى الإبطال.
        </div>
      </section>

      <div class="note">
        لن تُعرض أرقام أو نسب تقديرية قبل أن تُختبر وتُعاير — حسب المواصفات المقفلة.
      </div>
    </div>
  `;
}
