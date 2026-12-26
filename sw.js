const cachePrefix = 'tanks-game-shell-';
const cacheName = cachePrefix + '270-results-review2';
const scope = self.registration.scope;
const shell = new URL('index.html', scope).href;
// Cache the canonical directory directly so an index.html redirect is never replayed on navigation.
const assets = [scope, ...['battle-results.js?v=1','device-save.js?v=2','gem-hit.wav','gem-break.wav','gem.js?v=2.6.1','art.js?v=2.6.1', 'audio.js?v=march1', 'missions.js?v=2.6.1', 'terrain.js?v=2.6.1', 'expansion.js?v=2.6.1', 'briefing.js?v=2.6.1', 'reinforcements.js?v=2.6.1', 'garage.js?v=2.6.1', 'manifest.webmanifest', 'icons/tank-192.png', 'icons/tank-512.png']
  .map(path => new URL(path, scope).href)];

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(cacheName);
    await cache.addAll(assets.map(url => new Request(url, { cache: 'reload' })));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(names.filter(name => name.startsWith(cachePrefix) && name !== cacheName)
      .map(name => caches.delete(name)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', event => {
  const { request } = event;
  if (request.method !== 'GET' || !request.url.startsWith(scope)) return;
  if (request.mode === 'navigate') {
    const url = new URL(request.url);
    if (url.pathname !== new URL(scope).pathname && url.pathname !== new URL(shell).pathname) return;
    event.respondWith((async () => {
      try {
        const response = await fetch(request, { cache: 'no-cache' });
        if (response.status < 500) return response;
      } catch {
        // Use the offline game shell after the first successful visit.
      }
      return (await (await caches.open(cacheName)).match(scope)) || Response.error();
    })());
  } else if (assets.includes(request.url)) {
    event.respondWith((async () => (await (await caches.open(cacheName)).match(request)) || fetch(request))());
  }
});
