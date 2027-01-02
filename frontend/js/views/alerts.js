import { t } from '../i18n.js';

export function renderAlerts() {
  return `
    <div class="app-shell">
      <header class="topbar">
        <div class="brand"><div class="brand-text"><h1>${t('alertsOpportunities')}</h1></div></div>
        <span class="status-badge pending">${t('building')}</span>
      </header>
      <section class="card">
        <h2>${t('alertTypes')}</h2>
        <div class="empty" style="text-align:start">${t('alertTypeList')}</div>
      </section>
      <div class="note">${t('alertActivation')}</div>
    </div>
  `;
}
