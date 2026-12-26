const CACHE = 'radar-v0.1.0';
const ASSETS = [
  './', './index.html', './manifest.json',
  './css/tokens.css', './css/base.css', './css/app.css',
  './js/main.js', './js/router.js', './js/metals.js', './js/state.js',
  './js/views/home.js', './js/views/coin.js',
  './js/views/alerts.js', './js/views/radar-ai.js',
  './assets/icons/radar.svg',
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)));
  self.skipWaiting();
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(keys =>
      Promise.all(
        keys
          .filter(k => k.startsWith('radar-') && k !== CACHE)
          .map(k => caches.delete(k))
      )
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', e => {
  e.respondWith(
    caches.match(e.request).then(hit => hit || fetch(e.request))
  );
});
