export function renderAlerts() {
  return `
    <div class="app-shell">
      <header class="topbar">
        <div class="brand"><div class="brand-text"><h1>التنبيهات والفرص</h1></div></div>
        <span class="status-badge pending">قيد البناء</span>
      </header>

      <section class="card">
        <h2>أنواع التنبيهات المعتمدة (11)</h2>
        <div class="empty" style="text-align:right">
          🚀 فرصة انفجار سعري<br>
          🐋 دخول الحيتان · 🔴 خروج الحيتان<br>
          📈 اختراق مقاومة · 💰 دخول السيولة<br>
          ⚠️ احتمال انهيار<br>
          🐂 سيطرة الثيران · 🐻 سيطرة الدببة<br>
          📰 خبر مؤثر · 🔥 عملة جديدة · ⏳ فرصة انتهت
        </div>
      </section>

      <div class="note">
        هذه القائمة معتمدة في المواصفات. التفعيل الفعلي في الوحدة 23.
      </div>
    </div>
  `;
}
