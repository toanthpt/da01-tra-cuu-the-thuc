/* Trang tra cứu DA01: lưu trang trên máy để dùng khi không có mạng.
   Có mạng thì lấy bản mới nhất. Mạng chậm quá 2,5 giây hoặc mất mạng thì dùng bản đã lưu.
   Mỗi lần cập nhật trang phải đổi tên BAN, nhờ đó điện thoại bỏ bản cũ. */
const BAN = 'da01-tracuu-v[[PHIEN_BAN]]-[[NGAY]]';
const TEP = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/apple-touch-icon.png',
  './assets/logo_tk_circle.png',
  './assets/tiep_nhan_16_12_da_che.jpg',
  [[TEP_DU_LIEU]]
];
const CHO_TOI_DA = 2500; // mili giây

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const kho = await caches.open(BAN);
    await Promise.all(TEP.map(t => fetch(new Request(t, { cache: 'reload' })).then(r => r.ok ? kho.put(t, r) : null).catch(() => null)));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    const ten = await caches.keys();
    await Promise.all(ten.filter(t => t.startsWith('da01-tracuu-') && t !== BAN).map(t => caches.delete(t)));
    await self.clients.claim();
  })());
});

async function banDaLuu() {
  const kho = await caches.open(BAN);
  return (await kho.match('./index.html')) || (await kho.match('./'));
}

async function moTrang(yeuCau) {
  const tuMang = fetch(yeuCau).then(async r => {
    if (r && r.ok && r.type === 'basic') { const kho = await caches.open(BAN); await kho.put('./index.html', r.clone()); }
    return r;
  });
  tuMang.catch(() => {});
  try {
    const r = await Promise.race([tuMang, new Promise(xong => setTimeout(() => xong(null), CHO_TOI_DA))]);
    if (r) return r;
    return (await banDaLuu()) || (await tuMang);
  } catch (loi) {
    return (await banDaLuu()) || Response.error();
  }
}

self.addEventListener('fetch', e => {
  const y = e.request;
  if (y.method !== 'GET') return;
  const u = new URL(y.url), pham = new URL(self.registration.scope);
  if (u.origin !== pham.origin || !u.pathname.startsWith(pham.pathname)) return;
  const con = u.pathname.slice(pham.pathname.length);
  if (y.mode === 'navigate' || con === '' || con === 'index.html') { e.respondWith(moTrang(y)); return; }
  e.respondWith((async () => {
    const kho = await caches.open(BAN), co = await kho.match(y, { ignoreSearch: true });
    if (co) return co;
    const r = await fetch(y);
    if (r && r.ok && r.type === 'basic') kho.put(y, r.clone());
    return r;
  })());
});
