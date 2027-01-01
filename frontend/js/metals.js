import { getLocale, t } from './i18n.js';

const API_BASE = document.querySelector('meta[name="radar-api-base"]')?.content?.trim()
  || '/api/v1/markets/metals/spot/';
const SNAPSHOT_URL = new URL('../data/metals.json', import.meta.url);
const REFRESH_MS = 300_000;
const API_MAX_AGE_MS = 90_000;
const API_TIMEOUT_MS = 3_000;
const SNAPSHOT_MAX_AGE_MS = 360_000;
const METALS = [
  { symbol: 'XAU', nameKey: 'gold', unitKey: 'ounce' },
  { symbol: 'XAG', nameKey: 'silver', unitKey: 'ounce' },
  { symbol: 'XPT', nameKey: 'platinum', unitKey: 'ounce' },
  { symbol: 'XPD', nameKey: 'palladium', unitKey: 'ounce' },
  { symbol: 'HG', nameKey: 'copper', unitKey: 'pound' },
];

let timer = null;
let expiryTimer = null;
let visibilityHandler = null;
let activeRequest = false;

function formatTime(value) {
  return new Intl.DateTimeFormat(getLocale() === 'ar' ? 'ar-YE' : 'en-US', {
    dateStyle: 'short', timeStyle: 'medium', timeZone: 'Asia/Aden',
  }).format(new Date(value));
}

function normalizeQuote(quote, metal, maxAgeMs) {
  if (!quote || quote.symbol !== metal.symbol || quote.currency !== 'USD' ||
      quote.source_id !== 'gold_api' || !Number.isFinite(Number(quote.price)) ||
      Number(quote.price) <= 0 || typeof quote.updatedAt !== 'string') {
    throw new Error('invalid_quote');
  }
  const timestamp = Date.parse(quote.updatedAt);
  const age = Date.now() - timestamp;
  if (!Number.isFinite(timestamp) || age < -60_000) throw new Error('invalid_timestamp');
  if (age > maxAgeMs) throw new Error('stale_quote');
  return { ...quote, price: Number(quote.price), updatedAt: timestamp, maxAgeMs, expiresAt: timestamp + maxAgeMs };
}

async function fetchApiQuote(metal) {
  const response = await fetch(API_BASE + encodeURIComponent(metal.symbol), {
    headers: { Accept: 'application/json' },
    signal: AbortSignal.timeout(API_TIMEOUT_MS),
    cache: 'no-store',
  });
  if (!response.ok) throw new Error(response.status === 503 ? 'unavailable' : 'http_error');
  return normalizeQuote(await response.json(), metal, API_MAX_AGE_MS);
}

async function fetchSnapshot() {
  const response = await fetch(SNAPSHOT_URL, {
    headers: { Accept: 'application/json' },
    signal: AbortSignal.timeout(10_000),
    cache: 'no-store',
  });
  if (!response.ok) throw new Error('snapshot_unavailable');
  const snapshot = await response.json();
  if (snapshot.schema_version !== 1 || snapshot.source_id !== 'gold_api' ||
      snapshot.update_interval_seconds !== 300 || snapshot.max_age_seconds !== 360 ||
      !snapshot.quotes || typeof snapshot.quotes !== 'object') {
    throw new Error('invalid_snapshot');
  }
  const generatedAt = Date.parse(snapshot.generated_at);
  const snapshotAge = Date.now() - generatedAt;
  if (!Number.isFinite(generatedAt) || snapshotAge < -60_000 ||
      snapshotAge > SNAPSHOT_MAX_AGE_MS) {
    throw new Error('stale_snapshot');
  }
  const quotes = new Map();
  for (const metal of METALS) {
    const raw = snapshot.quotes[metal.symbol];
    if (raw?.status !== 'available') continue;
    try {
      const normalized = normalizeQuote(raw, metal, SNAPSHOT_MAX_AGE_MS);
      // The snapshot envelope and each provider quote have independent age limits.
      normalized.expiresAt = Math.min(normalized.expiresAt, generatedAt + SNAPSHOT_MAX_AGE_MS);
      quotes.set(metal.symbol, normalized);
    } catch {
      // A bad or stale individual symbol remains unavailable; never synthesize it.
    }
  }
  return { quotes, generatedAt };
}

function scheduleFreshnessCheck(root, rows) {
  if (expiryTimer !== null) clearTimeout(expiryTimer);
  expiryTimer = null;
  if (!root.isConnected) return;
  const remaining = rows
    .filter(row => row.quote)
    .map(row => row.quote.expiresAt - Date.now());
  if (!remaining.length) return;
  const nextExpiry = Math.min(...remaining);
  const check = () => {
    expiryTimer = null;
    if (!root.isConnected || document.hidden) return;
    // Hide expired values before network revalidation; never display stale prices while waiting.
    root.querySelectorAll('#metals-grid .metal-tile[data-expires-at]').forEach(tile => {
      if (Number(tile.dataset.expiresAt) <= Date.now()) {
        tile.classList.add('unavailable');
        tile.classList.remove('api-delivery', 'snapshot-delivery');
        const price = tile.querySelector('.metal-price');
        const unit = tile.querySelector('.metal-unit');
        if (price) price.textContent = '—';
        if (unit) unit.textContent = t('staleHidden');
      }
    });
    // Do not lose the expiry check when another refresh is still in flight.
    if (activeRequest) {
      expiryTimer = setTimeout(check, 250);
      return;
    }
    refresh(root);
  };
  expiryTimer = setTimeout(check, Math.max(0, nextExpiry) + 1);
}

function renderCard(metal, quote, error) {
  if (!quote) {
    const message = error === 'stale_quote' || error === 'stale_snapshot'
      ? t('staleHidden')
      : t('priceUnavailable');
    return `<article class="metal-tile unavailable">
      <div class="metal-name">${t(metal.nameKey)}</div>
      <div class="metal-price">—</div><div class="metal-unit">${message}</div>
    </article>`;
  }
  const price = new Intl.NumberFormat(getLocale() === 'ar' ? 'ar-YE' : 'en-US', {
    minimumFractionDigits: 2, maximumFractionDigits: 4,
  }).format(quote.price);
  const delivery = quote.delivery === 'snapshot' ? t('scheduledSnapshot') : t('fromSource');
  const ageSeconds = Math.max(0, Math.floor((Date.now() - quote.updatedAt) / 1000));
  const ageLabel = ageSeconds < 60 ? `${ageSeconds} ${t('seconds')}`
    : `${Math.floor(ageSeconds / 60)} ${t('minutes')}`;
  return `<article class="metal-tile ${quote.delivery === 'snapshot' ? 'snapshot-delivery' : 'api-delivery'}" data-expires-at="${quote.expiresAt}">
    <div class="metal-name">${t(metal.nameKey)}</div>
    <div class="metal-price" dir="ltr">${price} <small>USD</small></div>
    <div class="metal-unit">${t(metal.unitKey)} · ${delivery}</div>
    <div class="metal-time"><strong class="metal-age-badge" title="${t("dataAge")}">${ageLabel} · ${t("dataAge")}</strong><br>${t('sourceUpdated')}: ${formatTime(quote.updatedAt)}</div>
  </article>`;
}

async function refresh(root) {
  const grid = root.querySelector('#metals-grid');
  if (activeRequest || !grid || !root.isConnected || document.hidden) return;
  activeRequest = true;
  const status = root.querySelector('#metals-status');
  const updated = root.querySelector('#metals-updated');
  if (status) {
    status.className = 'status-badge pending';
    status.textContent = t('checkingPrices');
  }
  try {
    // Start the local snapshot and API requests together so a slow/unavailable
    // API cannot delay the static fallback behind its timeout.
    const [apiRows, snapshotResult] = await Promise.all([
      Promise.all(METALS.map(async metal => {
        try { return { metal, quote: await fetchApiQuote(metal) }; }
        catch (error) { return { metal, error: error?.message || 'unavailable' }; }
      })),
      fetchSnapshot().then(value => ({ value })).catch(() => ({ value: null })),
    ]);
    const snapshot = snapshotResult.value;
    const rows = apiRows.map(row => {
      if (row.quote) return { ...row, quote: { ...row.quote, delivery: 'api' } };
      const fallback = snapshot?.quotes.get(row.metal.symbol);
      return fallback
        ? { metal: row.metal, quote: { ...fallback, delivery: 'snapshot' } }
        : { ...row, error: row.error || 'unavailable' };
    });
    if (!root.isConnected) return;
    grid.innerHTML = rows.map(row => renderCard(row.metal, row.quote, row.error)).join('');
    scheduleFreshnessCheck(root, rows);
    const count = rows.filter(row => row.quote).length;
    const snapshotCount = rows.filter(row => row.quote?.delivery === 'snapshot').length;
    if (status) {
      status.className = `status-badge ${count === 5 && !snapshotCount ? 'online' : count ? 'pending' : 'offline'}`;
      status.textContent = !count ? t('pricesUnavailable')
        : snapshotCount ? `${t('scheduledViaGitHub')} · ${getLocale() === 'ar' ? `${count} من 5` : `${count} / 5`}`
          : t('pricesUpdated');
    }
    const newest = rows.filter(row => row.quote)
      .reduce((max, row) => Math.max(max, row.quote.updatedAt), 0);
    if (updated) {
      const sourceTime = newest ? formatTime(newest) : t('noData');
      const snapshotTime = snapshotCount && snapshot?.generatedAt
        ? ` · ${t('snapshotCreated')}: ${formatTime(snapshot.generatedAt)}` : '';
      updated.textContent = `${t("sourceUpdated")}: ${sourceTime}${snapshotTime}`;
    }
  } catch {
    if (root.isConnected) {
      if (status) {
        status.className = 'status-badge offline';
        status.textContent = t('updateFailed');
      }
      if (updated) updated.textContent = t('fetchFailed');
    }
  } finally {
    activeRequest = false;
  }
}

export function unmountMetals() {
  if (timer !== null) clearInterval(timer);
  if (expiryTimer !== null) clearTimeout(expiryTimer);
  timer = null;
  expiryTimer = null;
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
