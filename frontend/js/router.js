import { renderHome } from './views/home.js';
import { renderCoin } from './views/coin.js';
import { renderAlerts } from './views/alerts.js';
import { renderRadarAI } from './views/radar-ai.js';
import { mountMetals } from './metals.js';
import { setState } from './state.js';

const ROUTES = {
  '/home': { render: renderHome, label: 'الرئيسية', icon: '🏠' },
  '/coin': { render: renderCoin, label: 'عملة', icon: '📈' },
  '/alerts': { render: renderAlerts, label: 'التنبيهات', icon: '🔔' },
  '/radar-ai': { render: renderRadarAI, label: 'AI', icon: '🤖' },
};
function currentPath() {
  const h = window.location.hash.replace(/^#/, '');
  return ROUTES[h] ? h : '/home';
}
function renderNav(active) {
  return `<nav class="bottom-nav">${Object.entries(ROUTES).map(([path, r]) => `
    <button class="nav-item ${path === active ? 'active' : ''}" data-route="${path}">
      <span class="ico">${r.icon}</span><span>${r.label}</span>
    </button>`).join('')}</nav>`;
}
function render() {
  const root = document.getElementById('app');
  const path = currentPath();
  setState({ route: path });
  root.innerHTML = ROUTES[path].render() + renderNav(path);
  root.dataset.loading = 'false';
  root.querySelectorAll('[data-route]').forEach(btn => {
    btn.addEventListener('click', () => {
      const target = btn.dataset.route;
      if (target !== path) window.location.hash = target;
    });
  });
  if (path === '/home') mountMetals(root);
}
export function initRouter() {
  if (!window.location.hash) window.location.hash = '/home';
  window.addEventListener('hashchange', render);
  render();
}