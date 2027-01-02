import { renderHome } from './views/home.js';
import { renderCoin } from './views/coin.js';
import { renderAlerts } from './views/alerts.js';
import { renderRadarAI } from './views/radar-ai.js';
import { renderLegal } from './views/legal.js';
import { mountMetals, unmountMetals } from './metals.js';
import { setState } from './state.js';
import { applyLocale, getLocale, setLocale, t } from './i18n.js';

const ROUTES = {
  '/home': { render: renderHome, label: 'navHome', icon: '🏠' },
  '/coin': { render: renderCoin, label: 'navCoin', icon: '📈' },
  '/alerts': { render: renderAlerts, label: 'navAlerts', icon: '🔔' },
  '/radar-ai': { render: renderRadarAI, label: 'navAI', icon: '🤖' },
  '/legal': { render: renderLegal, label: 'navLegal', icon: 'ℹ️' },
};

function currentPath() {
  const path = window.location.hash.replace(/^#/, '');
  return ROUTES[path] ? path : '/home';
}

function renderNav(active) {
  return `<nav class="bottom-nav" aria-label="${getLocale() === 'ar' ? 'التنقل الرئيسي' : 'Main navigation'}">${Object.entries(ROUTES).map(([path, route]) => `
    <button class="nav-item ${path === active ? 'active' : ''}" data-route="${path}">
      <span class="ico" aria-hidden="true">${route.icon}</span><span>${t(route.label)}</span>
    </button>`).join('')}</nav>`;
}

function attachLocaleToggle(root) {
  const topbar = root.querySelector('.topbar');
  if (!topbar) return;
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'locale-toggle';
  button.textContent = t('languageButton');
  button.setAttribute('aria-label', getLocale() === 'ar' ? 'Switch language to English' : 'تغيير اللغة إلى العربية');
  button.addEventListener('click', () => setLocale(getLocale() === 'ar' ? 'en' : 'ar'));
  topbar.append(button);
}

function render() {
  const root = document.getElementById('app');
  const path = currentPath();
  unmountMetals();
  applyLocale();
  setState({ route: path });
  root.innerHTML = ROUTES[path].render() + renderNav(path);
  attachLocaleToggle(root);
  root.dataset.loading = 'false';
  root.querySelectorAll('[data-route]').forEach(button => {
    button.addEventListener('click', () => {
      const target = button.dataset.route;
      if (target !== path) window.location.hash = target;
    });
  });
  if (path === '/home') mountMetals(root);
}

export function initRouter() {
  applyLocale();
  if (!window.location.hash) window.location.hash = '/home';
  window.addEventListener('hashchange', render);
  window.addEventListener('radar:locale-change', render);
  render();
}
