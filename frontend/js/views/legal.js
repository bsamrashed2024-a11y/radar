import { t } from '../i18n.js';

export function renderLegal() {
  return `
    <div class="app-shell">
      <header class="topbar">
        <div class="brand">
          <div class="brand-icon">ℹ️</div>
          <div class="brand-text"><h1>${t('legalTitle')}</h1></div>
        </div>
        <span class="status-badge pending">${t('legalInfo')}</span>
      </header>

      <section class="card">
        <h2>${t('disclaimerTitle')}</h2>
        <p>${t('disclaimer1')}</p>
        <p>${t('disclaimer2')}</p>
        <p>${t('disclaimer3')}</p>
      </section>

      <section class="card">
        <h2>${t('sourcesTitle')}</h2>
        <ul>
          <li>${t('sourceMetals')}</li>
          <li>${t('sourceLiquidity')}</li>
          <li>${t('sourceDerivatives')}</li>
          <li>${t('sourceMacro')}</li>
        </ul>
        <p>${t('sourceLimits')}</p>
      </section>

      <section class="card">
        <h2>${t('privacyTitle')}</h2>
        <p>${t('privacy1')}</p>
        <p>${t('privacy2')}</p>
        <p>${t('privacy3')}</p>
      </section>

      <div class="note">${t('lastUpdated')}</div>
    </div>
  `;
}
