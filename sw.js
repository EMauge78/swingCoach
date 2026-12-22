/* Swing Cam - OPTIONAL service worker.
   Only caches the MediaPipe library + model downloads (cdn.jsdelivr.net, storage.googleapis.com) so the
   pose engine works offline at the range after the first load. It does NOT touch index.html, so app
   updates deploy normally. Delete this file (or the registration line) if you don't want it. */
const CACHE = 'swingcam-cdn-v1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const h = new URL(r.url).hostname;
  if (h !== 'cdn.jsdelivr.net' && h !== 'storage.googleapis.com') return;
  e.respondWith((async () => {
    const c = await caches.open(CACHE);
    const hit = await c.match(r);
    if (hit) return hit;
    const res = await fetch(r);
    if (res && res.status === 200) c.put(r, res.clone()).catch(() => { });
    return res;
  })());
});
