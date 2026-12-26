const API_BASE = '/api/v1/markets/metals/spot/';
const REFRESH_MS = 30_000;
const MAX_AGE_MS = 90_000;
const METALS = [
  { symbol: 'XAU', name: 'الذهب', unit: 'دولار / أونصة تروي' },
  { symbol: 'XAG', name: 'الفضة', unit: 'دولار / أونصة تروي' },
  { symbol: 'XPT', name: 'البلاتين', unit: 'دولار / أونصة تروي' },
  { symbol: 'XPD', name: 'البلاديوم', unit: 'دولار / أونصة تروي' },
  { symbol: 'HG', name: 'النحاس', unit: 'دولار / رطل' },
];

let timer = null;
let visibilityHandler = null;
let activeRequest = false;

function formatTime(value) {
  return new Intl.DateTimeFormat('ar', {
    dateStyle: 'short', timeStyle: 'medium', timeZone: 'Asia/Aden',
  }).format(new Date(value));
}

function renderCard(metal, quote, error) {
  if (!quote) {
    const message = error === 'stale_quote' ? 'السعر قديم — مخفي' : 'السعر غير متاح أو تجاوز حد الحداثة';
    return `<article class="metal-tile unavailable">
      <div class="metal-name">${metal.name}</div>
      <div class="metal-price">—</div><div class="metal-unit">${message}</div>
    </article>`;
  }
  const price = new Intl.NumberFormat('en-US', {
    minimumFractionDigits: 2, maximumFractionDigits: 4,
  }).format(quote.price);
  return `<article class="metal-tile">
    <div class="metal-name">${metal.name}</div>
    <div class="metal-price" dir="ltr">${price} <small>USD</small></div>
    <div class="metal-unit">${metal.unit}</div>
    <div class="metal-time">تحديث المصدر: ${formatTime(quote.updatedAt)}</div>
  </article>`;
}

async function fetchQuote(metal) {
  const response = await fetch(API_BASE + encodeURIComponent(metal.symbol), {
    headers: { Accept: 'application/json' },
    signal: AbortSignal.timeout(10_000),
    cache: 'no-store',
  });
  if (!response.ok) throw new Error(response.status === 503 ? 'unavailable' : 'http_error');
  const quote = await response.json();
  if (quote.symbol !== metal.symbol || quote.currency !== 'USD' ||
      quote.source_id !== 'gold_api' || !Number.isFinite(Number(quote.price)) ||
      Number(quote.price) <= 0 || typeof quote.updatedAt !== 'string') {
    throw new Error('invalid_quote');
  }
  const timestamp = Date.parse(quote.updatedAt);
  const age = Date.now() - timestamp;
  if (!Number.isFinite(timestamp) || age < -60_000) throw new Error('invalid_timestamp');
  if (age > MAX_AGE_MS) throw new Error('stale_quote');
  return { ...quote, price: Number(quote.price), updatedAt: timestamp };
}

async function refresh(root) {
  const grid = root.querySelector('#metals-grid');
  if (activeRequest || !grid || !root.isConnected || document.hidden) return;
  activeRequest = true;
  const status = root.querySelector('#metals-status');
  const updated = root.querySelector('#metals-updated');
  if (status) {
    status.className = 'status-badge pending';
    status.textContent = 'جارٍ التحديث';
  }
  try {
    const rows = await Promise.all(METALS.map(async metal => {
      try { return { metal, quote: await fetchQuote(metal) }; }
      catch (error) { return { metal, error: error?.message || 'unavailable' }; }
    }));
    if (!root.isConnected) return;
    grid.innerHTML = rows.map(row => renderCard(row.metal, row.quote, row.error)).join('');
    const count = rows.filter(row => row.quote).length;
    if (status) {
      status.className = `status-badge ${count === 5 ? 'online' : count ? 'pending' : 'offline'}`;
      status.textContent = count === 5 ? 'الأسعار محدثة' : count ? `متاح ${count} من 5` : 'المصدر غير متاح';
    }
    const newest = rows.filter(row => row.quote)
      .reduce((max, row) => Math.max(max, row.quote.updatedAt), 0);
    if (updated) updated.textContent = newest
      ? `آخر تحديث من المصدر: ${formatTime(newest)}`
      : 'لا توجد أسعار حديثة متاحة';
  } catch {
    if (root.isConnected) {
      if (status) {
        status.className = 'status-badge offline';
        status.textContent = 'تعذر تحديث الأسعار';
      }
      if (updated) updated.textContent = 'تعذر جلب بيانات حديثة';
    }
  } finally {
    activeRequest = false;
  }
}

export function unmountMetals() {
  if (timer !== null) clearInterval(timer);
  timer = null;
  if (visibilityHandler) document.removeEventListener('visibilitychange', visibilityHandler);
  visibilityHandler = null;
}

export function mountMetals(root) {
  if (!root.querySelector('#metals-grid')) return;
  unmountMetals();
  refresh(root);
  timer = setInterval(() => refresh(root), REFRESH_MS);
  visibilityHandler = () => {
    if (!document.hidden) refresh(root);
  };
  document.addEventListener('visibilitychange', visibilityHandler);
}
