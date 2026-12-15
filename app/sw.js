/* تواجد — service worker: بيخلي التطبيق قابل للتثبيت، وبيجيب دايماً أحدث نسخة وهو أونلاين */
var CACHE = 'tawajud-shell-v1';
self.addEventListener('install', function (e) { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    fetch(e.request).then(function (r) {
      try { var c = r.clone(); caches.open(CACHE).then(function (x) { x.put(e.request, c); }); } catch (err) {}
      return r;
    }).catch(function () { return caches.match(e.request); })
  );
});
