import { renderHome } from './views/home.js';
import { renderCoin } from './views/coin.js';
import { renderAlerts } from './views/alerts.js';
import { renderRadarAI } from './views/radar-ai.js';
import { renderLegal } from './views/legal.js';
import { mountMetals, unmountMetals } from './metals.js';
import { setState } from './state.js';

const ROUTES = {
  '/home': { render: renderHome, label: 'الرئيسية', icon: '🏠' },
  '/coin': { render: renderCoin, label: 'عملة', icon: '📈' },
  '/alerts': { render: renderAlerts, label: 'التنبيهات', icon: '🔔' },
  '/radar-ai': { render: renderRadarAI, label: 'AI', icon: '🤖' },
  '/legal': { render: renderLegal, label: 'معلومات', icon: 'ℹ️' },
};

function currentPath() {
  const path = window.location.hash.replace(/^#/, '');
  return ROUTES[path] ? path : '/home';
}

function renderNav(active) {
  return `<nav class="bottom-nav">${Object.entries(ROUTES).map(([path, route]) => `
    <button class="nav-item ${path === active ? 'active' : ''}" data-route="${path}">
      <span class="ico">${route.icon}</span><span>${route.label}</span>
    </button>`).join('')}</nav>`;
}

function render() {
  const root = document.getElementById('app');
  const path = currentPath();
  unmountMetals();
  setState({ route: path });
  root.innerHTML = ROUTES[path].render() + renderNav(path);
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
  if (!window.location.hash) window.location.hash = '/home';
  window.addEventListener('hashchange', render);
  render();
}
