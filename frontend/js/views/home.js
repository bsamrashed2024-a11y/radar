import { t } from '../i18n.js';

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
        <span class="status-badge offline">${t('sourcePending')}</span>
      </header>

      <button class="cta" data-route="/radar-ai">
        <span class="ico">🤖</span>
        <div class="txt">
          <strong>${t('askAI')}</strong>
          <span>${t('askAISub')}</span>
        </div>
      </button>

      <section class="card metals-card" aria-labelledby="metals-title">
        <div class="card-head">
          <h2 id="metals-title">${t('metalsTitle')}</h2>
          <span id="metals-status" class="status-badge pending" role="status" aria-live="polite" aria-atomic="true">${t('connecting')}</span>
        </div>
        <p class="metals-intro">${t('metalsIntro')}</p>
        <div id="metals-grid" class="metals-grid">
          <div class="empty metals-loading">${t('loadingPrices')}</div>
        </div>
        <div class="metals-footer">
          <span>${t('sourceLink')}: <a href="https://gold-api.com" target="_blank" rel="noopener noreferrer">Gold API</a></span>
          <span id="metals-updated">${t('metalsUpdated')}</span>
        </div>
        <p class="metals-disclaimer">${t('metalsDisclaimer')}</p>
      </section>

      <section class="card">
        <div class="card-head"><h2>${t('marketStatus')}</h2>
          <button class="more" data-route="/coin">${t('showAll')}</button>
        </div>
        <div class="empty">
          <strong>${t('analysisIncomplete')}</strong>
          ${t('marketClassificationPending')}
        </div>
      </section>

      <section class="card">
        <div class="card-head"><h2>${t('topOpportunities')}</h2>
          <button class="more" data-route="/alerts">${t('showAll')}</button>
        </div>
        <div class="empty">
          <strong>${t('noCalculatedOpportunities')}</strong>
          ${t('discoveryPending')}
        </div>
      </section>

      <section class="card">
        <div class="card-head"><h2>${t('whaleLiquidityAlerts')}</h2></div>
        <div class="empty"><strong>${t('noAlerts')}</strong>${t('alertsAppearWhenReady')}</div>
      </section>

      <section class="card">
        <div class="card-head"><h2>${t('importantNews')}</h2></div>
        <div class="empty"><strong>${t('newsSourcesPending')}</strong>${t('noUnverifiedNews')}</div>
      </section>
    </div>
  `;
}
