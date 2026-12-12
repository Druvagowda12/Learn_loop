const CACHE_NAME = 'learnloop-static-v1';

const STATIC_ASSETS = [
  '/static/style.css',
  '/static/script.js',
  '/static/favicon.svg',
  '/static/manifest.json',
  '/static/icons/icon-192.png',
  '/static/icons/icon-512.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(STATIC_ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((key) => key !== CACHE_NAME)
          .map((key) => caches.delete(key))
      )
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.method !== 'GET') return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  // Keep dynamic quiz, login, dashboard, and API routes network-first
  const isStaticAsset =
    url.pathname.startsWith('/static/') &&
    !url.pathname.startsWith('/static/lang/');

  if (isStaticAsset) {
    event.respondWith(
      caches.match(request).then((cached) => {
        if (cached) return cached;
        return fetch(request)
          .then((response) => {
            if (response && response.ok) {
              const copy = response.clone();
              caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
            }
            return response;
          })
          .catch(() => new Response('Offline', { status: 503, statusText: 'Offline' }));
      })
    );
    return;
  }

  // Network-first for HTML pages, quizzes, auth, and API endpoints
  event.respondWith(
    fetch(request).catch(() =>
      caches.match(request).then(
        (cached) => cached || new Response('Offline', { status: 503, statusText: 'Offline' })
      )
    )
  );
});
