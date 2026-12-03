/* Cache only public static assets, never pages, API data, financial values or sessions. */
const CACHE = 'ua-smartbudget-static-v1';
const PRECACHE = ['/static/manifest.webmanifest', '/static/icons/ua-smartbudget-192.png', '/static/icons/ua-smartbudget-512.png'];
self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(PRECACHE)));
  self.skipWaiting();
});
self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => key !== CACHE).map(key => caches.delete(key)))));
  self.clients.claim();
});
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  if (event.request.method !== 'GET' || url.origin !== self.location.origin || !url.pathname.startsWith('/static/')) return;
  event.respondWith(fetch(event.request).then(response => response).catch(() => caches.match(event.request)));
});
