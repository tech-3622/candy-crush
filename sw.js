const CACHE_NAME = 'candy-pwa-v1';
const ASSETS = [
  '/',
  '/style.css',
  '/script.js',
  '/manifest.json',
  '/icon.svg'
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener('activate', (e) => {
  e.waitUntil(self.clients.claim());
});

self.addEventListener('fetch', (e) => {
  // Network first, fallback to cache for offline decoy game
  e.respondWith(
    fetch(e.request).catch(() => caches.match(e.request))
  );
});
