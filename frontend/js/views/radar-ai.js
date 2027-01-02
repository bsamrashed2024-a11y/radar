import { t } from '../i18n.js';

export function renderRadarAI() {
  return `
    <div class="app-shell">
      <header class="topbar">
        <div class="brand"><div class="brand-text"><h1>Radar AI</h1></div></div>
        <span class="status-badge pending">${t('building')}</span>
      </header>
      <section class="card">
        <div class="empty">
          <strong>${t('aiBuildingTitle')}</strong>
          ${t('aiDescription')}
        </div>
      </section>
      <div class="note">${t('aiNoFake')}</div>
    </div>
  `;
}
