
const METAL_SOURCE = 'https://api.gold-api.com/price/';
const METAL_REFRESH_MS = 30_000;
const METAL_MAX_AGE_MS = 90_000;
const METALS = [
  { symbol: 'XAU', name: 'الذهب', unit: 'دولار / أونصة تروي' },
  { symbol: 'XAG', name: 'الفضة', unit: 'دولار / أونصة تروي' },
  { symbol: 'XPT', name: 'البلاتين', unit: 'دولار / أونصة تروي' },
  { symbol: 'XPD', name: 'البلاديوم', unit: 'دولار / أونصة تروي' },
  { symbol: 'HG', name: 'النحاس', unit: 'دولار / رطل' },
];
let metalTimer = null;
let metalRequestRunning = false;
function metalTime(value) {
  return new Intl.DateTimeFormat('ar', { dateStyle: 'short', timeStyle: 'medium', timeZone: 'Asia/Aden' }).format(new Date(value));
}
function metalCard(metal, quote, error) {
  if (!quote) return `<article class="metal-tile unavailable"><div class="metal-name">${metal.name}</div><div class="metal-price">—</div><div class="metal-unit">${error === 'stale_quote' ? 'السعر قديم — مخفي' : 'السعر غير متاح'}</div></article>`;
  const price = new Intl.NumberFormat('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 4 }).format(quote.price);
  return `<article class="metal-tile"><div class="metal-name">${metal.name}</div><div class="metal-price" dir="ltr">${price} <small>USD</small></div><div class="metal-unit">${metal.unit}</div><div class="metal-time">تحديث المصدر: ${metalTime(quote.updatedAt)}</div></article>`;
}
async function getMetalQuote(metal) {
  const response = await fetch(METAL_SOURCE + encodeURIComponent(metal.symbol), {
    headers: { Accept: 'application/json' }, mode: 'cors', signal: AbortSignal.timeout(10_000),
  });
  if (!response.ok) throw new Error(response.status === 429 ? 'rate_limited' : 'http_error');
  const data = await response.json();
  if (data.symbol !== metal.symbol || data.currency !== 'USD' ||
      !Number.isFinite(Number(data.price)) || Number(data.price) <= 0 ||
      typeof data.updatedAt !== 'string') throw new Error('invalid_quote');
  const updatedAt = Date.parse(data.updatedAt);
  if (!Number.isFinite(updatedAt) || updatedAt - Date.now() > 60_000) throw new Error('invalid_timestamp');
  if (Date.now() - updatedAt > METAL_MAX_AGE_MS) throw new Error('stale_quote');
  return { price: Number(data.price), updatedAt };
}
async function refreshMetalPrices(root) {
  const grid = root.querySelector('#metals-grid');
  if (metalRequestRunning || !grid || !root.isConnected || document.hidden) return;
  metalRequestRunning = true;
  const status = root.querySelector('#metals-status');
  const updated = root.querySelector('#metals-updated');
  if (status) { status.className = 'status-badge pending'; status.textContent = 'جارٍ التحديث'; }
  try {
    const rows = await Promise.all(METALS.map(async metal => {
      try { return { metal, quote: await getMetalQuote(metal) }; }
      catch (error) { return { metal, error: error?.message || 'unavailable' }; }
    }));
    grid.innerHTML = rows.map(row => metalCard(row.metal, row.quote, row.error)).join('');
    const count = rows.filter(row => row.quote).length;
    if (status) {
      status.className = `status-badge ${count === 5 ? 'online' : count ? 'pending' : 'offline'}`;
      status.textContent = count === 5 ? 'الأسعار محدثة' : count ? `متاح ${count} من 5` : 'المصدر غير متاح';
    }
    const newest = rows.filter(row => row.quote).reduce((max, row) => Math.max(max, row.quote.updatedAt), 0);
    if (updated) updated.textContent = newest ? `آخر تحديث من المصدر: ${metalTime(newest)}` : 'لا توجد أسعار حديثة متاحة';
  } finally { metalRequestRunning = false; }
}
function mountMetalPrices(root) {
  if (!root.querySelector('#metals-grid')) return;
  if (metalTimer) clearInterval(metalTimer);
  refreshMetalPrices(root);
  metalTimer = setInterval(() => refreshMetalPrices(root), METAL_REFRESH_MS);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) refreshMetalPrices(root); });
}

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
  if (path === '/home') mountMetalPrices(root);
}
export function initRouter() {
  if (!window.location.hash) window.location.hash = '/home';
  window.addEventListener('hashchange', render);
  render();
}