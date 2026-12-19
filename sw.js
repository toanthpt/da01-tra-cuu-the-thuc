/* DA01 Tra cứu thể thức thi đấu — Service Worker (kế thừa cơ chế Network-First offline từ mẫu)
   Ưu tiên tải bản mới nhất khi có mạng; mất mạng hoặc mạng chậm (> 6s) lập tức dùng bản lưu trên máy. */
const VER = 'da01-tracuu-v1.3-20261219';
const FILES = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/apple-touch-icon.png',
  './assets/logo_tk_circle.png',
  './assets/minh_chung_de_xuat_16_12.png'
];
const WAIT_MS = 6000;

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(VER);
    await Promise.all(FILES.map(u => fetch(new Request(u, { cache: 'reload' })).then(r => r.ok ? c.put(u, r) : null).catch(() => null)));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter(k => k.startsWith('da01-tracuu-') && k !== VER).map(k => caches.delete(k)));
    await self.clients.claim();
  })());
});

async function fromCache(req) {
  const c = await caches.open(VER);
  return (await c.match(req, { ignoreSearch: true })) || (await c.match('./index.html')) || (await c.match('./'));
}

async function pageFirst(req) {
  const c = await caches.open(VER);
  const net = fetch(req).then(r => { if (r && r.ok && r.type === 'basic') { c.put('./', r.clone()); c.put('./index.html', r.clone()); } return r; });
  net.catch(() => {});
  const timer = new Promise(res => setTimeout(() => res(null), WAIT_MS));
  try {
    const r = await Promise.race([net, timer]);
    if (r) return r;
    const hit = await fromCache(req); if (hit) return hit;
    return await net;
  } catch (err) {
    const hit = await fromCache(req); if (hit) return hit;
    return Response.error();
  }
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url), scope = new URL(self.registration.scope);
  if (url.origin !== scope.origin || !url.pathname.startsWith(scope.pathname)) return;
  const rel = url.pathname.slice(scope.pathname.length);
  if (req.mode === 'navigate' || rel === '' || rel === 'index.html') { e.respondWith(pageFirst(req)); return; }
  e.respondWith(caches.open(VER).then(c => c.match(req, { ignoreSearch: true }).then(hit => hit || fetch(req).then(r => {
    if (r && r.ok && r.type === 'basic') c.put(req, r.clone());
    return r;
  }))));
});
