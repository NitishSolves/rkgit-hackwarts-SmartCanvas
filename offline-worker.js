// Cache only the static app shell, never note data, URLs with note IDs, or analytics.
const CACHE_PREFIX = 'studycanvas-app-shell-';
// Increment the version whenever a cached shell file changes.
const CACHE = CACHE_PREFIX + 'v2';
const SHELL = [
  '/', '/styles.css', '/analytics-init.js', '/privacy.html',
  '/notes.html', '/notes-styles.css', '/notes-script.js', '/canvas.html',
  '/canvas-styles.css', '/canvas-script.js', '/pdf-export.js', '/offline-init.js',
  '/favicon.svg', '/favicon.ico', '/apple-touch-icon.png', '/site.webmanifest',
  '/icon-192.png', '/icon-512.png',
];
const NAVIGATION = new Set(['/', '/privacy.html', '/notes.html', '/canvas.html']);

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(
    SHELL.map((path) => new Request(path, { cache: 'reload', redirect: 'error' })),
  )));
});

// Let existing tabs finish editing before a new app shell takes over.
self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(names.filter((name) => name.startsWith(CACHE_PREFIX) && name !== CACHE)
      .map((name) => caches.delete(name)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);
  if (request.method !== 'GET' || url.origin !== self.location.origin) return;
  if (request.mode === 'navigate' ? !NAVIGATION.has(url.pathname) :
    url.search || !SHELL.includes(url.pathname) || NAVIGATION.has(url.pathname)) return;
  // A controlled tab reads one release's complete shell, not mixed online/offline files.
  event.respondWith((async () => {
    try {
      const cached = await (await caches.open(CACHE)).match(url.pathname);
      if (cached) return cached;
    } catch {
      // Storage may be unavailable; preserve the normal online request.
    }
    return fetch(request);
  })());
});
