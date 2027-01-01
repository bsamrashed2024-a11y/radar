import { t } from '../i18n.js';

export function renderCoin() {
  return `
    <div class="app-shell">
      <header class="topbar">
        <div class="brand"><div class="brand-text"><h1>${t('coinAnalysis')}</h1></div></div>
      </header>
      <section class="card">
        <div class="empty">
          <strong>${t('coinPage')}</strong>
          ${t('chooseCoin')}
          <br>${t('coinFields')}
        </div>
      </section>
      <div class="note">${t('noEstimatedNumbers')}</div>
    </div>
  `;
}
