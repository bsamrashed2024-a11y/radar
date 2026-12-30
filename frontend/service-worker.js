const BUILD_ID = '__RADAR_BUILD_ID__';
const CACHE = `radar-${BUILD_ID}`;
const ASSETS = [
  './', './index.html', './manifest.json',
  './css/tokens.css', './css/base.css', './css/app.css',
  './js/main.js', './js/router.js', './js/metals.js', './js/state.js',
  './js/views/home.js', './js/views/coin.js',
  './js/views/alerts.js', './js/views/radar-ai.js', './js/views/legal.js',
  './assets/icons/radar.svg',
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE).then(cache => cache.addAll(ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(
      keys.filter(key => key.startsWith('radar-') && key !== CACHE)
        .map(key => caches.delete(key))
    );
    await self.clients.claim();
  })());
});

function isNetworkFirst(request) {
  if (request.method !== 'GET') return false;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return false;
  return request.mode === 'navigate' ||
    url.pathname.endsWith('/data/metals.json') ||
    url.pathname.includes('/api/');
}

async function networkFirst(request) {
  const cache = await caches.open(CACHE);
  try {
    const response = await fetch(request);
    if (response && (response.ok || response.type === 'opaque')) {
      const cacheControl = response.headers.get('Cache-Control') || '';
      if (!/no-store/i.test(cacheControl)) {
        await cache.put(request, response.clone());
      }
      return response;
    }
    if (response && response.status >= 500) {
      const cached = await cache.match(request);
      if (cached) return cached;
    }
    return response;
  } catch {
    const cached = await cache.match(request);
    if (cached) return cached;
    if (request.mode === 'navigate') {
      const shell = await cache.match(new URL('./index.html', self.registration.scope).href);
      if (shell) return shell;
    }
    return Response.error();
  }
}

self.addEventListener('fetch', event => {
  const request = event.request;
  if (isNetworkFirst(request)) {
    event.respondWith(networkFirst(request));
    return;
  }
  if (request.method !== 'GET' || new URL(request.url).origin !== self.location.origin) {
    return;
  }
  event.respondWith(
    caches.match(request).then(cached => cached || fetch(request))
  );
});
