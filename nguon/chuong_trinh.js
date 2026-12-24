'use strict';
/* ===== 1. SỐ LIỆU ĐÓNG BĂNG 05/12/2026 =====
   Khối này do nguon/tao_app.py đọc từ các tệp trong thư mục du_lieu. Không sửa bằng tay. */
const DL = Object.freeze(/*[[DU_LIEU]]*/null);
const HO_SO = /*[[HO_SO]]*/null;
const DIA_CHI = '[[DIA_CHI]]';

/* ===== 2. TÊN GỌI VÀ HÀM NHỎ ===== */
const THE = ['LTT', 'BLT', 'VT'], CO = [4, 8, 16, 32], VO_HAN = Infinity;
/* Mỗi thể thức đá thế nào, viết một câu */
const CACH = { LTT: n => `Thua một trận là bị loại. Thắng đủ ${Math.log2(n)} trận thì vô địch.`, BLT: n => n === 4 ? 'Bốn đội đá vòng tròn, hai đội đầu bảng vào chung kết.' : `${n / 4} bảng, mỗi bảng 4 đội đá vòng tròn. Hai đội đầu mỗi bảng vào loại trực tiếp.`, VT: n => `Đội nào cũng gặp đủ ${n - 1} đội còn lại, mỗi đội một trận. Thắng nhiều nhất thì vô địch.` };
const TEN = { LTT: 'Loại trực tiếp', BLT: 'Chia bảng rồi loại trực tiếp', VT: 'Vòng tròn một lượt' };
const GON = { LTT: 'loại trực tiếp', BLT: 'chia bảng', VT: 'vòng tròn' };
const KB = { K1: 'Chênh đều', K2: 'Một đội vượt trội', K3: 'Ngang tài' };
const SUC = { K1: i => 1 - .7 * i / 7, K2: i => i ? .9 - .6 * (i - 1) / 6 : 1.8, K3: i => 1 - .2 * i / 7 };   // sức mạnh 8 đội, để vẽ hình
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const hoa = s => s[0].toUpperCase() + s.slice(1), nghin = x => String(x).replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0'), vn = (x, k) => x.toFixed(k).replace('.', ',').replace('-', '−'), so = s => Number(s.replace(',', '.').replace('−', '-'));
const gan = h => h.replace(/ ± /g, '\u00a0±\u00a0').replace(/± /g, '±\u00a0').replace(/ điểm %/g, '\u00a0điểm\u00a0%').replace(/(\d) (trận|đội|giải|ngày|mùa)/g, '$1\u00a0$2'); // giữ số và đơn vị trên cùng một dòng
const ic = t => `<svg class="i" aria-hidden="true"><use href="#i-${t}"/></svg>`, gl = tt => `<svg class="g" aria-hidden="true"><use href="#tt-${tt}"/></svg>`;
const DAU_ = (lop, bieu, chu) => `<span class="dau ${lop}"><svg aria-hidden="true"><use href="#i-${bieu}"/></svg><span class="an">${chu}</span></span>`;
const DAU = { '✓': DAU_('t', 'tich', 'hơn rõ'), '?': DAU_('h', 'dau-hoi', 'chưa phân biệt được'), '✗': DAU_('c', 'sai', 'ngược dự đoán'), qua: DAU_('c', 'sai', 'vượt quỹ'), bang: DAU_('h', 'bang-nhau', 'bằng nhau') };
const soTran = (n, tt) => DL.bang7[`${n}|${tt}`].M;
const baTheThuc = n => THE.map(tt => ({ tt, M: soTran(n, tt) })).sort((a, b) => a.M - b.M);   // xếp theo số trận tăng dần

/* ===== 3. QUY TẮC 4 BƯỚC =====
   traBang(n, quy, kb) nhận số đội, quỹ trận, kịch bản và trả về đề xuất kèm lý do.
   Hàm này không vẽ gì lên màn hình, nên có thể thử riêng: mở bảng điều khiển, gõ traBang(8, 20, 'K1'). */
const soF = (n, tt, kb) => n === 4 ? so(DL.bang7[`4|${tt}`][kb].replace(' (chính xác)', '')) : DL.o[`${n}|${tt}|${kb}`].f * 100;                       // số dùng để so
const chuF = (n, tt, kb) => { const [f, h] = DL.bang7[`${n}|${tt}`][kb].replace(' (chính xác)', '').split(' ± '); return { f, h }; };   // chữ hiển thị, nguyên văn Bảng 7
function traBang(n, quy, kb) {
  if (!CO.includes(n)) return { loai: 'chua-co-so-lieu' };
  // Bước 1: ba dòng của n đội, xếp theo số trận tăng dần
  const ba = baTheThuc(n);
  // Bước 2: bỏ thể thức vượt quỹ
  const con = ba.filter(d => d.M <= quy), bo = ba.filter(d => d.M > quy);
  if (!con.length) return { loai: 'quy-it', can: ba[0].M, ba, con, bo };
  // Bước 3 và 4: trong cột kb, lấy F cao nhất (bằng nhau thì lấy ít trận hơn), rồi so với phương án ít trận hơn ngay sau nó
  let i = con.reduce((t, d, j) => soF(n, d.tt, kb) > soF(n, con[t].tt, kb) ? j : t, 0);
  const cao = con[i], cacSo = [];
  while (i > 0) {
    const a = con[i], b = con[i - 1], s = soSanh(n, kb, a.tt, b.tt);
    cacSo.push({ a: a.tt, b: b.tt, them: a.M - b.M, ...s });
    if (s.dau === '✓') break;      // hơn rõ thì chọn F cao
    i--;                             // chưa phân biệt được thì lấy phương án ít trận hơn, rồi so tiếp
  }
  return { loai: 'de-xuat', ba, con, bo, cao, chon: con[i], so: cacSo };
}
/* Hiệu F của hai thể thức liền nhau về số trận. Từ 8 đội trở lên: lấy từ GT1.csv. Giải 4 đội: trừ hai số chính xác. */
function soSanh(n, kb, a, b) {
  if (n === 4) { const d = +(soF(4, a, kb) - soF(4, b, kb)).toFixed(2); return { hieu: vn(d, 1), d, h: 0, dau: d > 0 ? '✓' : 'bang' }; }
  const [hieu, dau] = DL.gt1[`${n}|${kb}|${a}>${b}`], [d, h] = hieu.split(' ± ').map(so); return { hieu, d, h, dau };
}
/* Chia trục số trận thành các đoạn, mỗi đoạn một thể thức nên chọn. Đề xuất chỉ có thể đổi tại số trận của một thể thức. */
function chiaDoan(n, kb) {
  const o = [{ tu: 0, loai: 'chua' }];
  for (const { M } of baTheThuc(n)) { const tt = traBang(n, M, kb).chon.tt; if (o[o.length - 1].tt !== tt) o.push({ tu: M, tt }); }
  return o;
}
/* Số đội không có trong Bảng 7. Chia bảng: mỗi đội đá ít nhất 2 trận vòng bảng nên cần hơn n trận, và không ít hơn mốc số đội liền dưới. */
const itNhatBLT = n => Math.max(n + 1, ...CO.filter(x => x < n).map(x => soTran(x, 'BLT')));
function chiaDoanKhac(n) { const l = n - 1, g = Math.min(n * (n - 1) / 2, itNhatBLT(n)); return [{ tu: 0, loai: 'chua' }, ...(g > l ? [{ tu: l, tt: 'LTT' }] : []), { tu: g, loai: 'khong-ro' }]; }

/* ===== 4. TRẠNG THÁI, ĐỊA CHỈ VÀ BỘ NHỚ MÁY ===== */
const MAC_DINH = { n: 8, khac: false, quy: 20, kb: 'K1', nhip: 3, ngay: 7, che: 'tran' };
const S = { ...MAC_DINH };
const nho = { doc(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, ghi(k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
const nguyen = (s, a, b) => /^\d{1,3}$/.test(String(s).trim()) && +s >= a && +s <= b ? +s : null; // chỉ nhận số nguyên trong khoảng
function nhan(doi, quy, kb) { // nhận lựa chọn từ địa chỉ hoặc bộ nhớ, giá trị sai thì bỏ
  const n = nguyen(doi, 2, 64), q = String(quy) === '0' ? VO_HAN : nguyen(quy, 1, 999), k = ['K1', 'K2', 'K3', '?'].includes(kb) ? kb : kb === 'chua-ro' ? '?' : null;
  if (n === null || q === null || k === null) return false;
  Object.assign(S, { n, khac: !CO.includes(n), quy: q, kb: k, che: 'tran' }); return true;
}
function docDiaChi() { const p = new URLSearchParams(location.search); return p.has('doi') && nhan(p.get('doi'), p.get('tran') ?? '20', p.get('kb') ?? 'K1'); }
const diaChi = () => `${/\.github\.io$/.test(location.hostname) ? location.origin + location.pathname.replace(/index\.html$/, '') : DIA_CHI}?doi=${S.n}&tran=${S.quy === VO_HAN ? 0 : S.quy}&kb=${S.kb === '?' ? 'chua-ro' : S.kb}`;

/* ===== 5. HÌNH NHỎ DÙNG CHUNG ===== */
const hinhSuc = kb => `<svg class="suc-cot" viewBox="0 0 44 38" aria-hidden="true">${[0, 1, 2, 3, 4, 5, 6, 7].map(i => `<rect x="${i * 5.5 + .5}" y="${(37.5 - SUC[kb](i) * 20.3).toFixed(1)}" width="4.4" height="${(SUC[kb](i) * 20.3).toFixed(1)}" rx=".9"/>`).join('')}</svg>`;
const hinhDoi = n => { const cot = { 4: 2, 8: 4, 16: 4, 32: 8 }[n], hang = n / cot; return `<svg class="cham-doi" viewBox="0 0 40 22" aria-hidden="true">${Array.from({ length: n }, (_, i) => `<circle cx="${20 + (i % cot - (cot - 1) / 2) * 4.9}" cy="${11 + (Math.floor(i / cot) - (hang - 1) / 2) * 4.9}" r="1.95"/>`).join('')}</svg>`; };
const vien = (M, [a, b]) => Math.min(1, Math.max(0, Math.log(M / a) / Math.log(b / a)));                    // vị trí 0 đến 1 trên thang logarit
/* Một dải màu: mỗi đoạn mang màu và hình của thể thức nên chọn. le = khoảng thụt hai đầu, bằng nửa bề rộng tay nắm. */
function veDai(ds, m, le = 0) {
  const X = x => `(${le}px + (100% - ${2 * le}px) * ${x.toFixed(4)})`;
  return ds.map((d, i) => { const a = i ? vien(d.tu - .5, m) : 0, z = i + 1 < ds.length ? vien(ds[i + 1].tu - .5, m) : 1; if (z - a < .004) return '';
    return `<i${d.tt ? ` data-tt="${d.tt}"` : ` class="${d.loai}"`} style="left:${i ? `calc${X(a)}` : 0};right:${z < 1 ? `calc(100% - ${X(z)})` : 0}">${z - a < .075 ? '' : d.tt ? gl(d.tt) : d.loai === 'chua' ? ic('cam') : '?'}</i>`; }).join('');
}
/* Sơ đồ thể thức, vẽ đúng số đội. Mỗi chỗ hai nhánh gặp nhau, hoặc mỗi đoạn nối hai chấm, là một trận.
   Nét vàng là đường đi của một nhà vô địch: mỗi trận đội đó phải đá là một đoạn vàng. */
function soDo(tt, n, mau = '#fff', vang = 'var(--vang)') {
  const W = 250, H = 132, cham = (x, y, r = 3) => `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}"/>`;
  let d = '', c = '', v = '', cv = '', net = n > 16 ? 1.4 : 2, netV = n > 16 ? 2.4 : 3.4, mo = 1;
  // nhánh loại trực tiếp từ x0 đến x1, có `cho` chỗ; k = chỗ của nhà vô địch (−1 là không vẽ); thang(j) = true nếu cặp j chỉ có một đội
  const nhanh = (x0, x1, cho, k = -1, thang = () => false) => {
    const R = Math.log2(cho), X = l => x0 + l * (x1 - x0) / (R + 1), r = cho > 16 ? 1.5 : cho > 8 ? 2 : 3;
    let Y = Array.from({ length: cho }, (_, i) => 5 + (i + .5) * (H - 10) / cho);
    for (let l = 0; l <= R; l++) {
      const tren = [];
      for (let i = 0; i < Y.length; i += 2) {
        const cuaVD = k >= 0 && k >> 1 === i >> 1;
        if (l === R) { d += `M${X(l)} ${Y[0]}H${X(l + 1)}`; if (k >= 0) v += `M${X(l)} ${Y[0]}H${X(l + 1)}`; if (!R) c += cham(X(0), Y[0]); break; }
        const giua = (Y[i] + Y[i + 1]) / 2; tren.push(giua);
        if (l === 0 && thang(i / 2)) { c += cham(X(1), giua, r); if (cuaVD) cv += cham(X(1), giua, r + 1.6); continue; }
        d += `M${X(l)} ${Y[i]}H${X(l + 1)}V${Y[i + 1]}H${X(l)}`; if (l === 0) c += cham(X(0), Y[i], r) + cham(X(0), Y[i + 1], r);
        if (cuaVD) { v += `M${X(l)} ${Y[k]}H${X(l + 1)}V${giua}`; if (l === 0) cv += cham(X(0), Y[k], r + 1.6); }
      }
      Y = tren; k = k >= 0 ? k >> 1 : k;
    }
  };
  if (tt === 'LTT') {
    let luy = 2; while (luy < n) luy *= 2;
    const cap = luy / 2, mien = luy - n, bo = j => Math.floor((j + 1) * mien / cap) > Math.floor(j * mien / cap), nua = cap / 2, cho = luy / 2;
    nhanh(5, W / 2, cho, Math.max(0, cho / 2 - 1), j => bo(j)); nhanh(W - 5, W / 2, cho, -1, j => bo(j + nua)); cv += cham(W / 2, H / 2, 7.5);
  } else if (tt === 'BLT') {
    const b = n / 4, cot = b > 2 ? 2 : 1, hang = b / cot, o = H / hang, a = Math.min(46, o - 14), rong = cot * a + (cot - 1) * 16;
    for (let i = 0; i < b; i++) { const x = 5 + (i % cot) * (a + 16), y = Math.floor(i / cot) * o + (o - a) / 2, g = [[x + a, y], [x, y], [x + a, y + a], [x, y + a]]; for (let p = 0; p < 4; p++) { c += cham(...g[p], b > 4 ? 2.2 : 3); for (let q = p + 1; q < 4; q++) { const s = `M${g[p].join(' ')}L${g[q].join(' ')}`; if (!i && !p) v += s; else d += s; } } if (!i) cv += cham(...g[0], b > 4 ? 3.6 : 4.8); }
    const m = 5 + rong + 13; d += `M${m} ${H / 2 - 7}l7 7-7 7`; nhanh(m + 20, W - 10, n / 2, Math.max(0, n / 4 - 1)); cv += cham(W - 10, H / 2, 7.5);
  } else {
    const g = Array.from({ length: n }, (_, i) => [W / 2 + 59 * Math.sin(2 * Math.PI * i / n), H / 2 + 1 - 57 * Math.cos(2 * Math.PI * i / n)].map(z => +z.toFixed(1)));
    for (let p = 0; p < n; p++) { c += cham(...g[p], n > 16 ? 2 : 3); for (let q = p + 1; q < n; q++) { const s = `M${g[p].join(' ')}L${g[q].join(' ')}`; if (!p) v += s; else d += s; } }
    net = { 4: 2, 8: 1.4, 16: .85, 32: .5 }[n]; netV = { 4: 3.4, 8: 2.6, 16: 1.6, 32: 1 }[n]; mo = n > 8 ? .7 : .8; cv = cham(...g[0], 7.5);
  }
  const da = tt === 'LTT' ? Math.log2(n) : tt === 'BLT' ? 3 + Math.log2(n / 2) : n - 1;
  return `<svg class="so-do-hinh" viewBox="0 0 ${W} ${H}" role="img" aria-label="Sơ đồ ${GON[tt]}, ${n} đội"><path d="${d}" fill="none" stroke="${mau}" stroke-width="${net}" stroke-linejoin="round" stroke-linecap="round" opacity="${mo}"/><g fill="${mau}">${c}</g><path d="${v}" fill="none" stroke="${vang}" stroke-width="${netV}" stroke-linejoin="round" stroke-linecap="round"/><g fill="${vang}">${cv}</g></svg>${CO.includes(n) ? `<figcaption>Nhà vô địch đá ${da} trận</figcaption>` : ''}`;
}
const CUP = 'M5 2h10v2h3v2.5a3.5 3.5 0 0 1-3.5 3.5h-.3A5 5 0 0 1 11 12.9V15h2.5v2.5h-7V15H9v-2.1A5 5 0 0 1 5.8 10h-.3A3.5 3.5 0 0 1 2 6.5V4h3zM3.7 5.7v.8a1.8 1.8 0 0 0 1.5 1.8A9 9 0 0 1 5 7V5.7zM16.3 5.7H15V7c0 .4 0 .9-.2 1.3a1.8 1.8 0 0 0 1.5-1.8z'.replace(/(\.\d*?[1-9])0+(?=\D)/g, '$1');

/* ===== 6. PHẦN CHỌN ===== */
const VI_DU = [[8, 20, 'K1', '8 đội, chênh đều'], [8, 20, 'K3', '8 đội, ngang tài'], [24, 24, 'K1', 'Giải nữ 24 lớp'], [21, 24, 'K1', 'Giải nam 21 lớp'], [4, 8, 'K1', 'Chung kết 4 đội'], [32, 0, 'K2', '32 đội, một đội vượt trội']];
$('#vi-du').insertAdjacentHTML('beforeend', VI_DU.map(([n, q, k, t]) => `<button type="button" data-vd="${n},${q},${k}">${hinhSuc(k)}${t}</button>`).join(''));
$('#doi').innerHTML = CO.map(n => `<label><input type="radio" name="doi" value="${n}"><span>${hinhDoi(n)}<b>${n}</b></span></label>`).join('') + `<label><input type="radio" name="doi" value="khac"><span>${ic('but')}<b>Khác</b></span></label>`;
$('#luc').innerHTML = Object.keys(KB).map(k => `<label><input type="radio" name="kb" value="${k}"><span>${hinhSuc(k)}<b>${KB[k]}</b></span></label>`).join('') + '<label><input type="radio" name="kb" value="?"><span><span class="hoi-lon" aria-hidden="true">?</span><b>Chưa rõ</b></span></label>';

const mienThuoc = () => { const Ms = S.khac ? [S.n - 1, Math.min(S.n * (S.n - 1) / 2, itNhatBLT(S.n))] : baTheThuc(S.n).map(d => d.M); return [Math.max(.72, Math.min(...Ms) * .57), Math.max(...Ms, 2) * (S.khac ? 2.4 : 2.1)]; };
const quyTu = x => { const [a, b] = mienThuoc(); return x >= .985 ? VO_HAN : Math.max(1, Math.round(a * Math.pow(b / a, x))); };
const rongO = o => { o.style.width = Math.max(1, o.value.length) * .63 + .2 + 'em'; };
function veChon() {
  $$('input[name="doi"]').forEach(i => i.checked = i.value === (S.khac ? 'khac' : String(S.n))); $('#khac').hidden = !S.khac;
  if (document.activeElement !== $('#so-doi')) { $('#so-doi').value = S.n; $('#loi-doi').textContent = ''; }
  $$('input[name="kb"]').forEach(i => i.checked = i.value === S.kb);
  const vh = S.quy === VO_HAN, ngay = S.che === 'ngay';
  $$('[data-che]').forEach(b => b.setAttribute('aria-pressed', b.dataset.che === S.che)); $('#theo-tran').hidden = ngay; $('#theo-ngay').hidden = !ngay; $('#so-ngay').textContent = S.ngay; $('#so-nhip').textContent = S.nhip;
  if (document.activeElement !== $('#quy')) { $('#quy').value = vh ? '' : S.quy; $('#loi-quy').textContent = ''; }
  rongO($('#quy')); rongO($('#so-doi')); $('#o-quy').classList.toggle('vo-han', vh); $('#o-quy span').textContent = vh ? 'Đủ cả ba' : 'trận'; $('#vo-han').setAttribute('aria-pressed', vh);
  // thước đổi màu: chỉ vẽ lại khi đổi số đội hoặc kịch bản
  const m = mienThuoc(), khoa = `${S.n}|${S.khac}|${S.kb}`;
  if (veChon.khoa !== khoa) {
    veChon.khoa = khoa; const baDai = !S.khac && S.kb === '?', ds = S.khac ? [chiaDoanKhac(S.n)] : baDai ? Object.keys(KB).map(k => chiaDoan(S.n, k)) : [chiaDoan(S.n, S.kb)];
    $('#thuoc').classList.toggle('ba', baDai); $('#dai').innerHTML = ds.map(d => `<div class="dai">${veDai(d, m, 11)}</div>`).join('');
    const moc = new Map(); ds.forEach(d => d.slice(1).forEach(x => moc.set(x.tu, baDai ? '' : x.tt || '')));
    let truoc = -1; $('#moc').innerHTML = [...moc].filter(([M]) => { const v = vien(M - .5, m), giu = v < .94 && v - truoc > .1; if (giu) truoc = v; return giu; }).map(([M, tt]) => `<button type="button" class="mc" data-quy="${M}"${tt ? ` data-tt="${tt}"` : ''} style="--x:${vien(M - .5, m).toFixed(4)}" aria-label="Đặt quỹ ${M} trận">${M}</button>`).join('') + `<span class="vh" aria-hidden="true">${ic('vohan')}</span>`;
    $('#nhac').textContent = S.khac ? 'Đoạn có dấu ? là chưa đủ số liệu để chọn.' : baDai ? 'Ba dải từ trên xuống: K1, K2, K3.' : 'Kéo thanh màu: màu nào, chọn thể thức đó.';
  }
  const x = vh ? 1 : Math.min(.975, vien(S.quy, m)), t = $('#truot'); if (document.activeElement !== t || quyTu(t.value / 1000) !== S.quy) t.value = Math.round(x * 1000);
  t.setAttribute('aria-valuetext', vh ? 'Không giới hạn' : `${S.quy} trận`);
  $$('#vi-du button').forEach(b => { const [n, q, k] = b.dataset.vd.split(','), trung = +n === S.n && (+q || VO_HAN) === S.quy && k === S.kb; b.setAttribute('aria-pressed', trung); if (trung) { const h = b.parentElement; if (b.offsetLeft < h.scrollLeft || b.offsetLeft + b.offsetWidth > h.scrollLeft + h.clientWidth) h.scrollLeft = b.offsetLeft - 40; } });
}

/* ===== 7. KẾT QUẢ BẰNG HÌNH ===== */
const phanTram = (n, tt, kb) => `${chuF(n, tt, kb).f}%`;
const soNgay = M => Math.ceil(M / S.nhip);
const dau4 = (chu, h2, cau, lop = 'cach') => `<div><p class="nhan"><span class="so">4</span>${chu}</p><h2>${h2}</h2>${cau ? `<p class="${lop}">${cau}</p>` : ''}</div>`;
const baO = ds => `<ul class="o3">${ds.map(([b, s, c]) => `<li><div>${ic(b)}<b${String(s).length > 5 ? ' class="dai-so"' : ''}>${s}</b></div><small>${c}</small></li>`).join('')}</ul>`;
const nutHang = ds => `<div class="nut-hang">${ds.join('')}</div>`;
const NUT_GUI = `<button type="button" class="nut" data-viec="gui">${ic('gui')}Gửi</button>`, NUT_IN = `<button type="button" class="nut" data-viec="in">${ic('in')}In</button>`;
const oGoi = (bieu, ten, trong) => `<div class="goi-o"><span class="bieu">${bieu}</span><h4>${ten}</h4><div>${trong}</div></div>`;
const doiChieu = (ds, tran, mau) => `<div class="doi-chieu"${mau ? ` style="--mau:${mau}"` : ''}>${ds.map(([t, v, c], i) => `<div class="${i ? 'moi' : ''}"><span>${t}</span><span><i style="width:calc((100% - 58px) * ${(v / tran).toFixed(4)})"></i>${c}%</span></div>`).join('')}</div>`;

/* Lưới 100 chiếc cúp: f chiếc màu vàng, đường gạch bao phần chỉ nhờ may rủi (100/n chiếc) */
function veCup(f, ru, h) {
  const k = $('#kq-cup');
  if (!k.querySelector('.cp')) k.innerHTML = `<h3>${ic('cup')}Cứ 100 giải theo mô hình</h3><div class="cup-trong"><svg viewBox="-1 -1 202 202" role="img" id="luoi-cup">${Array.from({ length: 100 }, (_, i) => `<g transform="translate(${i % 10 * 20} ${Math.floor(i / 10) * 20})"><path class="cp" fill-rule="evenodd" d="${CUP}"/></g>`).join('')}<path class="ru"/></svg><div class="cup-chu"><p class="v"><b></b>giải đội mạnh nhất vô địch</p><p class="k"><b></b>giải đội khác vô địch</p><p class="r"><span></span></p></div></div>`;
  const khoa = `${f}|${ru}|${h}`; if (k.dataset.khoa === khoa && k.querySelector('.v b').textContent) return; k.dataset.khoa = khoa;
  const le = f - Math.floor(f); $('#cn1').setAttribute('offset', le); $('#cn2').setAttribute('offset', le);
  k.querySelectorAll('.cp').forEach((p, i) => { p.style.fill = i + 1 <= f ? 'var(--vang)' : i < f ? 'url(#cupNua)' : ''; p.style.transitionDelay = `${i * 4}ms`; });
  const r = Math.floor(ru / 10), du = ru - r * 10; k.querySelector('.ru').setAttribute('d', !r ? `M0 0H${du * 20}V20H0z` : du < .01 ? `M0 0H200V${r * 20}H0z` : `M0 0H200V${r * 20}H${du * 20}V${r * 20 + 20}H0z`);
  const v = Math.round(f); k.querySelector('.v b').textContent = v; k.querySelector('.k b').textContent = 100 - v; k.querySelector('.r span').textContent = `Nếu chỉ nhờ may rủi: ${vn(+ru.toFixed(1), Number.isInteger(ru) ? 0 : 1)} giải`;
  $('#luoi-cup').setAttribute('aria-label', `Khoảng ${v} trong 100 giải đội mạnh nhất vô địch${h ? `, sai số ${h} điểm phần trăm` : ''}; nếu chỉ nhờ may rủi thì ${vn(ru, 1)} giải`);
}
/* Bảng hình của quy tắc 4 bước: mỗi thể thức một hàng, lần lượt qua bước 2 (số trận), bước 3 (F) và bước 4 (chọn) */
function veLan(hang, o) {
  const co = !o.khongF, M = Math.max(...hang.map(d => d.M)), xa = o.quy === VO_HAN || o.quy > 1.6 * M, tranM = xa ? M * 1.02 : o.quy / .6, tranF = co ? Math.max(...hang.map(d => d.f)) : 1;
  const rs = o.rongSo || 28, tu = rs + 6, rM = d => `calc((100% - ${tu}px) * ${Math.min(1, d.M / tranM).toFixed(4)})`, vach = xa ? '' : `<span class="vach" style="left:calc(${tu}px + (100% - ${tu}px) * .6)"></span>`, rsF = o.n === 4 ? 45 : 38, tuF = rsF + 6;
  return `<div class="lan${co ? '' : ' khong-f'}" style="--rs:${rs}px"><div class="lan-dau"><span></span><span>${ic('tran')}Số trận</span>${co ? `<span>${ic('cup')}F, %</span>` : ''}<span></span></div>${hang.map(d => `<div class="lan-hang${d.thang ? ' thang' : d.loai ? ' loai' : ''}" data-tt="${d.tt}"><span class="ten">${gl(d.tt)}${hoa(GON[d.tt])}</span><button type="button" class="o${d.qua ? ' qua' : ''}" data-quy="${d.quy || d.M}" aria-label="${hoa(GON[d.tt])} cần ${d.chuM || d.M} trận${d.qua ? ', vượt quỹ' : ''}. Đặt quỹ bằng số này"><b>${d.chuM || nghin(d.M)}</b><i data-k="m${d.tt}" style="width:${rM(d)}"></i>${vach}</button>${co ? `<button type="button" class="o f" data-goc="${d.goc}" aria-label="F ${d.chuF}%. Xem số liệu gốc"><b style="--rs:${rsF}px">${d.chuF}</b><i data-k="f${d.tt}" style="width:calc((100% - ${tuF}px) * ${(d.f / tranF).toFixed(4)})"></i><span class="ru2" style="left:calc(${tuF}px + (100% - ${tuF}px) * ${(o.ru / tranF).toFixed(4)})"></span></button>` : ''}<span class="ket${d.qua ? ' do' : ''}">${d.ket}</span></div>`).join('')}</div>
    <p class="lan-chu">${xa ? '' : `<span class="q">quỹ ${o.quy} trận</span>`}${co ? `<span class="r">may rủi ${vn(+o.ru.toFixed(o.n === 32 ? 1 : 2), Number.isInteger(o.ru) ? 0 : o.n === 16 ? 2 : 1)}%</span>` : ''}</p>`;
}
function hangLan(r, n, quy, kb) { // ghi kết cục của từng thể thức
  const c = r.chon, s = r.so || [];
  return r.ba.map(d => {
    const qua = d.M > quy, thang = c && c.tt === d.tt, bo = s.find(x => x.a === d.tt && x.dau !== '✓'), thua = s.find(x => x.b === d.tt && x.dau === '✓');
    const ket = thang ? `<span class="cup">${ic('cup')}</span>chọn` : qua ? `${DAU.qua}vượt ${d.M - quy}` : bo ? `${DAU[bo.dau]}${bo.dau === '?' ? 'chưa rõ' : 'bằng nhau'}` : thua ? n === 4 ? 'F thấp hơn' : 'kém rõ' : d.M > c.M ? soSanh(n, kb, d.tt, c.tt).dau === 'bang' ? `${DAU.bang}bằng nhau` : `${DAU['?']}chưa rõ` : 'F thấp hơn';
    return { ...d, f: soF(n, d.tt, kb), chuF: chuF(n, d.tt, kb).f, goc: `${n}|${d.tt}|${kb}`, qua, thang, loai: !thang, ket };
  });
}
function cauLyDo(r, n, quy, kb) {
  const c = r.chon, s = r.so[r.so.length - 1], F = tt => phanTram(n, tt, kb);
  if (r.con.length === 1) return `Chỉ <b>${GON[c.tt]}</b> vừa quỹ ${quy} trận.`;
  if (s && s.dau === '✓') return `Trong các thể thức vừa quỹ, <b>${GON[c.tt]}</b> có F cao nhất và hơn ${GON[s.b]} ${s.hieu} điểm %${n === 4 ? ' (số chính xác)' : ', hơn rõ'}.`;
  const a = s ? s.a : r.con[r.con.findIndex(d => d.tt === c.tt) + 1].tt, x = soSanh(n, kb, a, c.tt), it = soTran(n, a) - c.M;
  return x.dau === 'bang' ? `${hoa(GON[a])} và ${GON[c.tt]} cùng F = ${F(c.tt)}, nên chọn <b>${GON[c.tt]}</b>, đỡ ${it} trận.` : `${hoa(GON[a])} ${x.d > 0 ? `chỉ nhỉnh hơn ${x.hieu}` : `không cao hơn (hiệu ${x.hieu})`} điểm %, chưa phân biệt được, nên chọn <b>${GON[c.tt]}</b>, đỡ ${it} trận.`;
}
/* Trục hiệu: vạch dày là khoảng tin cậy 95% của hiệu hai tỉ lệ, đường đứng là số 0 */
const trucHieu = (d, h, [a, b], dau) => { const x = v => (v - a) / (b - a), l = x(d - h), z = x(d + h), mau = `var(--${dau === '✓' ? 'tich' : dau === '✗' ? 'cheo' : 'hoi'})`; return `<div class="truc0" style="--x0:${x(0).toFixed(4)};--dm:${mau}"><u class="${h ? dau === '?' ? 'm' : '' : 'd'}" style="left:${(l * 100).toFixed(2)}%;width:${h ? Math.max(.8, (z - l) * 100).toFixed(2) : 0}%"></u></div>`; };
const mienHieu = ds => { const lon = Math.max(...ds.map(x => x.d + x.h), .5), be = Math.min(...ds.map(x => x.d - x.h), 0); return [Math.min(be * 1.25, -lon * .16), lon * 1.12]; };
function veHieu(n, quy, kb) {
  const ba = baTheThuc(n), ds = [1, 2].map(i => ({ a: ba[i], b: ba[i - 1], ...soSanh(n, kb, ba[i].tt, ba[i - 1].tt) })), m = mienHieu(ds);
  return `<h3>${ic('can')}Hơn rõ hay chưa rõ?</h3><div class="hieu">${ds.map(x => `<div data-tt="${x.a.tt}"><div class="dong"><span>${gl(x.a.tt)}<b>${hoa(GON[x.a.tt])}</b> so với ${GON[x.b.tt]}</span><span class="chip">${x.hieu}${DAU[x.dau]}</span></div>${trucHieu(x.d, x.h, m, x.dau)}</div>`).join('')}<div class="truc0-chu" style="--x0:${(-m[0] / (m[1] - m[0])).toFixed(4)}"><span class="kt">kém</span><span class="k0">0</span><span class="kp">hơn, điểm %</span></div></div><p class="cau">${gan(n === 4 ? 'Giải 4 đội là số tính chính xác nên chỉ là một chấm, không có khoảng.' : ds.every(x => x.dau === '✓') ? 'Cả hai vạch nằm trọn bên phải số 0: hơn rõ.' : 'Vạch đứt chạm số 0: chưa phân biệt được, nên lấy phương án ít trận hơn.')}</p>`;
}
/* Bản đồ của một số đội: ba dải ứng với ba kịch bản, đường đứng là quỹ đang chọn */
function veBanDo(n, kb) {
  const m = mienThuoc(), moc = [...new Set(Object.keys(KB).flatMap(k => chiaDoan(n, k).slice(1).map(d => d.tu)))];
  return `<h3>${ic('do')}Nếu quỹ trận hoặc thực lực khác đi</h3><div class="bd co-con">${Object.keys(KB).map(k => `<button type="button" class="kn${k === kb ? ' dang' : ''}" data-kb="${k}" aria-label="${KB[k]}">${hinhSuc(k)}${k}</button><button type="button" class="dai${k === kb ? ' dang' : ''}" data-do="${n}|${k}" aria-label="Kịch bản ${KB[k]}: ${chiaDoan(n, k).slice(1).map(d => `từ ${d.tu} trận chọn ${GON[d.tt]}`).join(', ')}">${veDai(chiaDoan(n, k), m)}</button>`).join('')}<span></span><div class="truc-x">${moc.map(M => `<span style="--x:${vien(M - .5, m).toFixed(4)}">${M}</span>`).join('')}</div><div class="con"></div></div>`;
}
function datVachQuy(quy) { // dời đường đứng của bản đồ đến quỹ đang chọn
  const c = $('#kq-do .con'), x = quy === VO_HAN ? .985 : Math.min(.965, vien(quy, mienThuoc())); if (!c) return;
  c.classList.toggle('phai', quy === VO_HAN); c.dataset.c = quy === VO_HAN ? 'không hạn' : quy + ' trận'; c.style.left = `calc(53px + (100% - 53px) * ${x.toFixed(4)})`;
}
function oLuatPhu(n, tt, kb) { // gợi ý xếp hạt giống hoặc đá play-off, kèm số đã đo
  if (n === 4 && S.quy >= 7) return oGoi(ic('coi'), 'Vòng tròn 4 đội, bằng điểm thì đá play-off', `${doiChieu([['Chia bảng', so(DL.cx[kb].BLT), DL.cx[kb].BLT], ['Vòng tròn', so(DL.cx[kb].PO), DL.cx[kb].PO]], 78, 'var(--VT)')}<p>Hai số tính chính xác.${kb === 'K1' ? ` Trung bình ${DL.tn1['VT 4 đội'].L3.Mtb} trận mỗi mùa.` : ''}</p>`);
  if (tt === 'LTT') return oGoi(ic('buc'), 'Xếp hạt giống, không thêm trận', `${doiChieu([['Bốc thăm', DL.tn2.S0.f, DL.tn2.S0.F], ['Hạt giống', DL.tn2.S1.f, DL.tn2.S1.F]], .34)}<p>+${DL.tn2.hieu[0]} điểm %. Đo ở 8 đội, K1, xếp đúng thực lực.</p>`);
  const c = tt === 'BLT' ? 'BLT 8 đội' : 'VT 8 đội', d = DL.tn1[c]; return oGoi(ic('coi'), 'Bằng điểm thì đá play-off, đừng bốc thăm', `${doiChieu([['Bốc thăm', d.L1.f, d.L1.F], ['Play-off', d.L3.f, d.L3.F]], .36)}<p>+${DL.gt4[c][0]} điểm %, thêm ${d.L3.them} trận mỗi mùa. Đo ở ${GON[tt]} 8 đội, K1.</p>`);
}
function oMocToi(r, n, quy, kb) { // thêm bao nhiêu trận thì đề xuất đổi
  for (const d of r.bo) { const m = traBang(n, d.M, kb), c = m.chon; if (c.tt !== r.chon.tt) { const tran = Math.max(soF(n, c.tt, kb), soF(n, r.chon.tt, kb)) * 1.25; return oGoi(gl(c.tt), `Thêm ${d.M - quy} trận thì đổi sang ${GON[c.tt]}`, `${doiChieu([[hoa(GON[r.chon.tt]).replace('Loại trực tiếp', 'Loại TT'), soF(n, r.chon.tt, kb), chuF(n, r.chon.tt, kb).f], [hoa(GON[c.tt]), soF(n, c.tt, kb), chuF(n, c.tt, kb).f]], tran, `var(--${c.tt})`)}<p>Cần quỹ ${d.M} trận, khoảng ${soNgay(d.M)} ngày.</p>`); } }
  return oGoi(ic('vuong'), 'Thêm trận nữa cũng không đổi', `<p>${hoa(GON[r.chon.tt])} đã là lựa chọn cuối cùng của quy tắc cho ${n} đội, ${KB[kb].toLowerCase()}.</p>`);
}
function ketMot(n, quy, kb) {
  const r = traBang(n, quy, kb), c = r.chon, F = chuF(n, c.tt, kb);
  return { lop: '', tt: c.tt, cup: () => veCup(soF(n, c.tt, kb), 100 / n, F.h),
    chinh: `${dau4('Nên chọn', TEN[c.tt], CACH[c.tt](n))}<figure class="so-do">${soDo(c.tt, n)}</figure>${baO([['tran', c.M, 'trận'], ['lich', soNgay(c.M), `ngày, ${S.nhip} trận/ngày`], ['cup', `${F.f}%`, F.h ? `F, ± ${F.h} điểm %` : 'F, tính chính xác']])}${nutHang([NUT_GUI, `<button type="button" class="nut" data-goc="${n}|${c.tt}|${kb}">${ic('kho')}Số liệu</button>`, NUT_IN])}`,
    lan: `<h3>${ic('buoc')}Vì sao chọn như vậy</h3>${veLan(hangLan(r, n, quy, kb), { quy, n, ru: 100 / n })}<p class="cau">${gan(cauLyDo(r, n, quy, kb))}</p>`,
    hieu: veHieu(n, quy, kb), do: veBanDo(n, kb), goi: `<h3>${ic('den')}Làm thêm cho công bằng hơn</h3><div class="goi">${gan(oLuatPhu(n, c.tt, kb) + oMocToi(r, n, quy, kb))}</div>`,
    thanh: { tt: c.tt, nho: `Nên chọn, ${n} đội, ${KB[kb].toLowerCase()}`, to: `${hoa(GON[c.tt])}, ${c.M} trận`, f: phanTram(n, c.tt, kb) }, doc: `Nên chọn ${GON[c.tt]}, ${c.M} trận, F ${phanTram(n, c.tt, kb)}.` };
}
const thang100 = (a, b) => Math.round(100 * a / (a + b));   // đội mạnh sức a gặp đội sức b 100 trận thì thắng mấy trận, tính từ công thức p = a/(a + b)
const CHIA = [['K1', 1, .3], ['K2', 1.8, .3], ['K3', 1, .8]];
function ketBa(n, quy) {
  const ds = Object.keys(KB).map(k => ({ k, c: traBang(n, quy, k).chon })), mot = ds.every(d => d.c.tt === ds[0].c.tt), c = ds[0].c;
  return { lop: 'ba', tt: mot ? c.tt : '', chinhLop: `khong-hinh${mot ? '' : ' trung'}`,
    chinh: `${dau4(mot ? 'Nên chọn, ở cả ba kịch bản' : 'Đề xuất đổi theo thực lực các đội', mot ? TEN[c.tt] : 'Chạm vào hình sát với giải của mình')}<div class="ba-o">${ds.map(d => `<button type="button" data-kb="${d.k}" data-tt="${d.c.tt}">${hinhSuc(d.k)}<small class="k">${KB[d.k]} (${d.k})</small><b>${gl(d.c.tt)}${hoa(GON[d.c.tt])}</b><span class="f">${phanTram(n, d.c.tt, d.k)}<small>${d.c.M} trận</small></span></button>`).join('')}</div>${nutHang([NUT_GUI, NUT_IN])}`,
    cup: `<h3>${ic('kieu')}Chọn kịch bản nào cho sát?</h3><p style="font-size:14px;margin-top:4px">Đội mạnh nhất gặp đội yếu nhất 100 trận thì thắng:</p><div class="chia">${CHIA.map(([k, a, b]) => `<div>${hinhSuc(k)}<div class="th"><i style="width:${thang100(a, b)}%">${thang100(a, b)}</i></div><p>${KB[k]} (${k})</p></div>`).join('')}</div>`,
    lan: `<h3>${ic('bang')}Ba dòng ${n} đội của Bảng 7, F (%)</h3><table class="b7 nho7"><colgroup><col><col><col><col></colgroup><thead><tr><th scope="col">Thể thức</th>${Object.keys(KB).map(k => `<th scope="col">${hinhSuc(k)}${k}</th>`).join('')}</tr></thead><tbody>${dongB7(n, quy, false)}</tbody></table>`,
    do: veBanDo(n, ''), goi: `<h3>${ic('den')}Ước lượng thực lực</h3><div class="goi">${oGoi(ic('buc'), 'Xem thành tích năm trước', '<p>Có lớp năm nào cũng bỏ xa các lớp khác: K2. Các lớp thắng thua qua lại: K3. Còn lại: K1.</p>')}${oGoi(ic('tin'), 'Đây là ước lượng', '<p>Dự án chưa đo sức mạnh của các lớp thật, nên Ban tổ chức tự chọn kịch bản.</p>')}</div>`,
    thanh: mot ? { tt: c.tt, nho: 'Nên chọn, cả ba kịch bản', to: `${hoa(GON[c.tt])}, ${c.M} trận`, f: '' } : { tt: '', nho: 'Đổi theo thực lực các đội', to: 'Xem ba trường hợp', f: '' }, doc: mot ? `Nên chọn ${GON[c.tt]} ở cả ba kịch bản.` : 'Đề xuất đổi theo thực lực các đội.' };
}
const oTranThieu = (co, can) => `<div class="o-tran${can <= 8 ? ' to' : can <= 16 ? ' vua' : ''}" role="img" aria-label="Có ${co} trận, cần ${can} trận">${Array.from({ length: can }, (_, i) => i < co ? `<span>${ic('tran')}</span>` : '<span class="t">+</span>').join('')}</div>`;
function ketThieu(n, quy, kb) {
  const can = n - 1, k = kb === '?' ? 'K1' : kb, r = traBang(n, quy, k);
  return { lop: 'ba', chinhLop: 'thieu', chinh: `${dau4('Quỹ trận chưa đủ', `${n} đội cần ít nhất ${can} trận`, `Ít trận nhất là loại trực tiếp. Quỹ đang là ${quy} trận.`, 'loi-ke')}<figure class="so-do">${soDo('LTT', n)}</figure>${nutHang([`<button type="button" class="nut" data-quy="${can}">${ic('tran')}Đặt quỹ ${can} trận</button>`])}`,
    cup: `<h3>${ic('tran')}Còn thiếu ${can - quy} trận</h3>${oTranThieu(quy, can)}<p class="cau">Ô vàng là số trận đang có, ô gạch là số trận còn thiếu.</p>`, lan: `<h3>${ic('buoc')}Cả ba thể thức đều vượt quỹ</h3>${veLan(hangLan(r, n, quy, k), { quy, n, ru: 100 / n })}`, do: veBanDo(n, kb), goi: `<h3>${ic('den')}Làm sao đủ trận?</h3><div class="goi">${oGoi(ic('lich'), `Đá ${S.nhip} trận mỗi ngày thì cần ${soNgay(can)} ngày`, '<p>Bấm “Ngày” ở bước 2 để tính theo số ngày của trường mình.</p>')}${oGoi(ic('doi'), quy > 1 ? `Hoặc giảm còn ${quy + 1} đội` : 'Hoặc giảm số đội', `<p>Loại trực tiếp cần số trận bằng số đội trừ 1${quy > 1 ? `, nên ${quy} trận vừa đủ cho ${quy + 1} đội` : ''}.</p>`)}</div>`,
    thanh: { tt: '', thieu: true, nho: 'Quỹ trận chưa đủ', to: `Cần ít nhất ${can} trận`, f: '' }, doc: `Quỹ trận quá ít. ${n} đội cần ít nhất ${can} trận.` };
}
/* Số đội không có trong Bảng 7: chỉ so số trận bằng công thức, không suy ra F.
   l, g, v = số trận của loại trực tiếp, chia bảng (ít nhất), vòng tròn; thang = số đội vào thẳng vòng sau. */
function tinhKhac(n, quy) {
  let luy = 1; while (luy < n) luy *= 2; const l = n - 1, v = n * (n - 1) / 2, g = itNhatBLT(n), vuaL = l <= quy;
  return { l, v, g, vuaL, chiL: vuaL && quy < Math.min(v, g), thang: luy - n };
}
function ketKhac(n, quy) {
  const { l, v, g, vuaL, chiL, thang } = tinhKhac(n, quy), duoi = CO.filter(x => x < n).pop(), Q = quy === VO_HAN ? 'không giới hạn' : `${quy} trận`;
  const hang = [{ tt: 'LTT', M: l, qua: !vuaL, thang: chiL, ket: chiL ? `<span class="cup">${ic('cup')}</span>chọn` : vuaL ? `${DAU['✓']}vừa quỹ` : `${DAU.qua}vượt ${l - quy}` }, { tt: 'BLT', M: g, quy: g, chuM: `trên ${g - 1}`, qua: quy < g, ket: quy < g ? `${DAU.qua}vượt quỹ` : `${DAU['?']}chưa tính` }, { tt: 'VT', M: v, quy: Math.min(v, 999), qua: v > quy, ket: v > quy ? `${DAU.qua}vượt ${nghin(v - quy)}` : `${DAU['✓']}vừa quỹ` }].filter(d => n > 3 || d.tt !== 'BLT').map(d => ({ ...d, loai: !d.thang }));
  const h2 = !vuaL ? `${n} đội cần ít nhất ${l} trận` : chiL ? 'Giữ loại trực tiếp, xếp hạt giống' : n === 2 ? 'Hai đội chỉ đá một trận' : 'Chưa đủ số liệu để chọn thay';
  const nut = x => x === n ? `<span class="trong"><span class="nut-m">${n}</span>chưa có</span>` : `<button type="button" data-moc="${x}" aria-label="Xem giải ${x} đội"><span class="nut-m">${x}</span>xem</button>`;
  return { lop: 'khac', tt: chiL ? 'LTT' : '', chinhLop: !vuaL ? 'thieu' : chiL ? '' : 'trung',
    chinh: `${dau4(!vuaL ? 'Quỹ trận chưa đủ' : chiL ? 'Nhóm đề xuất' : `Giải ${n} đội`, h2, ...(chiL ? ['Thua một trận là bị loại. Tách các đội mạnh về hai nhánh khác nhau, không bốc thăm.'] : [!vuaL ? `Quỹ ${Q} còn thiếu ${l - quy} trận, kể cả khi đá loại trực tiếp.` : 'Có thể thức nhiều trận hơn cũng vừa quỹ, nhưng dự án chưa mô phỏng số đội này.', 'loi-ke']))}<figure class="so-do">${soDo('LTT', n)}</figure>${chiL ? baO([['tran', l, 'trận'], ['lich', soNgay(l), `ngày, ${S.nhip} trận/ngày`], ['toi-nhanh', thang, 'đội vào thẳng vòng sau']]) : ''}${nutHang([...(!vuaL ? [`<button type="button" class="nut" data-quy="${l}">${ic('tran')}Đặt quỹ ${l} trận</button>`] : []), NUT_GUI, NUT_IN])}`,
    cup: `<h3>${ic('cot')}Vì sao không có số F cho ${n} đội?</h3><div class="truc-doi">${[...CO, n].sort((a, b) => a - b).map(nut).join('')}</div><p class="cau">Dự án chỉ mô phỏng 4, 8, 16 và 32 đội. Đoán F từ hai mốc bên cạnh sẽ ra con số không có căn cứ.</p>`,
    lan: `<h3>${ic('buoc')}So số trận với quỹ</h3>${veLan(hang, { quy, n, khongF: true, rongSo: 58 })}<p class="cau">${gan(chiL ? `Với quỹ ${Q}, chỉ <b>loại trực tiếp</b> là vừa. Chia bảng cần hơn ${g - 1} trận${duoi && soTran(duoi, 'BLT') === g ? `, vì giải ${duoi} đội đã cần ${g}` : ''}.` : !vuaL ? `Thể thức ít trận nhất cũng cần ${l} trận.` : 'Quy tắc 4 bước cần số F, nên trang không chọn thay.')}</p>`,
    goi: `<h3>${ic('den')}Làm thêm cho công bằng hơn</h3><div class="goi">${oGoi(ic('buc'), 'Xếp hạt giống theo thành tích năm trước', `${doiChieu([['Bốc thăm', DL.tn2.S0.f, DL.tn2.S0.F], ['Hạt giống', DL.tn2.S1.f, DL.tn2.S1.F]], .34)}<p>Số đo ở 8 đội, K1, xếp đúng thực lực. Không dùng con số này cho ${n} đội.</p>`)}${thang ? oGoi(ic('toi-nhanh'), `${thang} đội vào thẳng vòng sau`, '<p>Dành suất vào thẳng cho các đội hạt giống, để các đội mạnh gặp nhau muộn hơn.</p>') : oGoi(ic('kieu'), 'Không đội nào vào thẳng', '<p>Tách các đội mạnh về hai nhánh khác nhau, để họ gặp nhau muộn hơn.</p>')}</div>`,
    thanh: { tt: chiL ? 'LTT' : '', thieu: !vuaL, nho: chiL ? `Nhóm đề xuất, ${n} đội` : !vuaL ? 'Quỹ trận chưa đủ' : `Giải ${n} đội`, to: !vuaL ? `Cần ít nhất ${l} trận` : chiL ? `Loại trực tiếp, ${l} trận` : 'So số trận từng thể thức', f: '' }, doc: `${h2}.` };
}
const cuHTML = {};   // nội dung đang có của từng ô: kéo thước mà ô không đổi thì không vẽ lại, nên máy yếu vẫn mượt
function dat(id, html) { // thay nội dung một ô, giữ chuyển động của các thanh
  const o = $(id); o.hidden = !html; if (!html || cuHTML[id] === html) return; cuHTML[id] = html; const cu = {}; o.querySelectorAll('[data-k]').forEach(e => cu[e.dataset.k] = e.style.width); o.innerHTML = html;
  const ds = [...o.querySelectorAll('[data-k]')].filter(e => cu[e.dataset.k] && cu[e.dataset.k] !== e.style.width).map(e => [e, e.style.width]); if (ds.length) { ds.forEach(([e]) => e.style.width = cu[e.dataset.k]); o.offsetWidth; ds.forEach(([e, w]) => e.style.width = w); }
}
function veKetQua() {
  const { n, quy, kb } = S, t = S.khac ? ketKhac(n, quy) : traBang(n, quy, 'K1').loai === 'quy-it' ? ketThieu(n, quy, kb) : kb === '?' ? ketBa(n, quy) : ketMot(n, quy, kb);
  $('#ban').className = `ban ${t.lop}`; const c = $('#kq-chinh'); c.className = `chinh ${t.chinhLop || ''}`; c.dataset.tt = t.tt || ''; if (cuHTML.chinh !== t.chinh) { cuHTML.chinh = t.chinh; c.innerHTML = gan(t.chinh); }
  if (typeof t.cup === 'function') { $('#kq-cup').hidden = false; cuHTML['#kq-cup'] = ''; t.cup(); } else dat('#kq-cup', t.cup);
  dat('#kq-lan', t.lan); dat('#kq-hieu', t.hieu); dat('#kq-do', t.do); datVachQuy(quy); dat('#kq-goi', t.goi);
  const b = $('#thanh-kq'), x = t.thanh; b.className = `${b.classList.contains('lan-di') ? 'lan-di' : ''} ${x.thieu ? 'thieu' : ''}`; b.dataset.tt = x.tt; b.innerHTML = `${x.tt ? gl(x.tt) : ic(x.thieu ? 'cam' : 'buoc')}<span><small>${x.nho}</small><b>${x.to}</b></span><span class="f">${x.f}${ic('xuong')}</span>`;
  clearTimeout(veKetQua.h); veKetQua.h = setTimeout(() => { $('#doc-kq').textContent = t.doc; }, 500);
}
function veLoi(chu) { // nhập sai thì không giữ đề xuất cũ trên màn hình
  $('#ban').className = 'ban'; const c = $('#kq-chinh'); c.className = 'chinh thieu khong-hinh'; c.dataset.tt = ''; cuHTML.chinh = ''; c.innerHTML = dau4('Chưa có đề xuất', chu, 'Sửa lại số ở phần chọn, kết quả sẽ hiện ngay.', 'loi-ke');
  ['#kq-cup', '#kq-lan', '#kq-hieu', '#kq-do', '#kq-goi'].forEach(i => $(i).hidden = true);
  const b = $('#thanh-kq'); b.classList.add('thieu'); b.dataset.tt = ''; b.innerHTML = `${ic('cam')}<span><small>Chưa có đề xuất</small><b>${chu}</b></span>`; $('#doc-kq').textContent = '';
}
function ve() { veChon(); veKetQua(); if (!$('#bang-7').hidden) veMucBang7(); nho.ghi('da01_chon', JSON.stringify([S.n, S.quy === VO_HAN ? 0 : S.quy, S.kb])); }

/* ===== 8. MỤC BẢNG 7 ===== */
function dongB7(n, quy, dam = true) { // ba dòng của n đội, mỗi ô có số, dấu, sai số và thanh độ dài theo F
  const ba = baTheThuc(n), cao = ba.reduce((a, b) => soF(n, b.tt, 'K1') > soF(n, a.tt, 'K1') ? b : a).tt;
  return ba.map((d, i) => `<tr data-tt="${d.tt}" class="${d.M > quy ? 'mo' : dam && d.tt === cao ? 'cao' : ''}"><th scope="row"><div>${gl(d.tt)}<span>${hoa(GON[d.tt])}<small>${d.M} trận${d.M > quy ? ', vượt' : ''}</small></span></div></th>${Object.keys(KB).map(k => { const c = chuF(n, d.tt, k), g = i && n > 4 ? DL.gt1[`${n}|${k}|${d.tt}>${ba[i - 1].tt}`] : null; return `<td${dam && !S.khac && S.n === n && S.kb === k ? ` class="dang d${i}"` : ''}><button type="button" data-goc="${n}|${d.tt}|${k}">${c.f}${g ? ' ' + DAU[g[1]] : ''}<small>${c.h ? '± ' + c.h : 'chính xác'}</small><span class="th"><i style="width:${(soF(n, d.tt, k) / 65 * 100).toFixed(1)}%"></i></span></button></td>`; }).join('')}</tr>`).join('');
}
const M_CHUNG = [2.3, 760];
let kb5 = 'K1', kb3 = 'K2';
const nutKB = (el, k) => { el.innerHTML = Object.keys(KB).map(x => `<button type="button" data-k="${x}" aria-pressed="${x === k}">${hinhSuc(x)}${KB[x]}</button>`).join(''); };
function veMucBang7() {
  $('#b7-dau').innerHTML = `<tr><th scope="col">Thể thức</th>${Object.keys(KB).map(k => `<th scope="col">${hinhSuc(k)}${k}<small>${KB[k].toLowerCase()}</small></th>`).join('')}</tr>`;
  $('#b7').innerHTML = CO.map(n => `<tr class="nhom"><th colspan="4" scope="rowgroup">${hinhDoi(n)}${n} đội<span>may rủi ${vn(+(100 / n).toFixed(2), n === 4 ? 0 : n === 8 ? 1 : 2)}%</span></th></tr>${dongB7(n, VO_HAN)}`).join('');
  $('#ban-do-lon').innerHTML = `<div class="bd to">${CO.map(n => `<div class="nhom-doi">${hinhDoi(n)}${n} đội</div>${Object.keys(KB).map(k => { const day = !S.khac && S.n === n && (S.kb === k || S.kb === '?'); return `<span class="kn${day ? ' dang' : ''}">${hinhSuc(k)}${k}</span><div style="position:relative"><button type="button" class="dai" data-do="${n}|${k}|c" aria-label="${n} đội, ${KB[k].toLowerCase()}: ${chiaDoan(n, k).slice(1).map(d => `từ ${d.tu} trận chọn ${GON[d.tt]}`).join(', ')}">${veDai(chiaDoan(n, k), M_CHUNG)}</button>${day ? `<span class="diem" style="left:${((S.quy === VO_HAN ? .985 : vien(S.quy, M_CHUNG)) * 100).toFixed(2)}%"></span>` : ''}</div>`; }).join('')}`).join('')}<span></span><div class="truc-x" style="margin-top:3px">${[3, 7, 15, 31, 63, 120, 496].map(M => `<span style="--x:${vien(M - .5, M_CHUNG).toFixed(4)}">${M}</span>`).join('')}</div></div>`;
  veRung(); vuaCao($('#hinh5'), veHinh5);
}
$('#chu-do').innerHTML = THE.map(tt => `<span data-tt="${tt}">${gl(tt)}${hoa(GON[tt])}</span>`).join('') + '<span class="chua">chưa đủ trận</span>';
const hinhDiem = { LTT: (x, y) => `<path d="M${x - 6.5} ${y - 5}h13l-6.5 11z"/>`, BLT: (x, y) => `<rect x="${x - 5.5}" y="${y - 5.5}" width="11" height="11"/>`, VT: (x, y) => `<circle cx="${x}" cy="${y}" r="6.3"/>` };
const netDut = { LTT: '7 5', BLT: '', VT: '' }, dayNet = { LTT: 2.5, BLT: 2.6, VT: 3.5 };
/* Đặt nhãn cạnh điểm: thử 8 vị trí quanh điểm, chọn vị trí ít đè lên đường, điểm và nhãn khác nhất */
function datNhan(ds, doan, can, k) {
  const cat = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  const mau = doan.flatMap(([a, b]) => { const m = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 3); return Array.from({ length: m + 1 }, (_, i) => [a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m]); });
  return ds.map(q => {
    let tot = null;
    for (const r of [9, 13, 18]) [[1, -1], [1, 1], [-1, 1], [-1, -1], [0, -1], [0, 1], [1, 0], [-1, 0]].forEach(([u, v], i) => {
      const cx = q.x + u * (r + q.w / 2) * (v ? .86 : 1), cy = q.y + v * (r + q.h / 2) * (u ? .8 : 1), o = [cx - q.w / 2, cy - q.h / 2, cx + q.w / 2, cy + q.h / 2];
      let gia = i * .4 + (r - 9) * .7 + (q.tt === 'LTT' && u > 0 || q.tt === 'VT' && u < 0 ? 7 : 0); for (const z of can) gia += cat(o, z); for (const [x, y] of mau) if (x > o[0] - 1 && x < o[2] + 1 && y > o[1] - 1 && y < o[3] + 1) gia += 14;
      if (o[0] < k[0] || o[1] < k[1] || o[2] > k[2] || o[3] > k[3]) gia += 1e4;
      if (!tot || gia < tot.gia) tot = { gia, cx, cy, o };
    });
    can.push(tot.o); return { ...q, ...tot };
  });
}
function veHinh5(them = 0) { // F theo số trận, ba đường ba thể thức
  const hop = $('#hinh5'), W = Math.max(240, hop.clientWidth), H = (W < 480 ? 290 : 236) + them, l = 34, p = 12, t = 26, b = 44, max = { K1: 50, K2: 70, K3: 35 }[kb5], n = S.khac ? 8 : S.n, hep = W < 480 || n === 4; nutKB($('#loc5'), kb5);
  const X = M => l + 6 + (Math.log(M) - Math.log(2.8)) / (Math.log(560) - Math.log(2.8)) * (W - l - p - 12), Y = v => t + (1 - v / max) * (H - t - b);
  let s = `<svg viewBox="0 0 ${W} ${H}" role="group" aria-label="F theo số trận, kịch bản ${kb5}"><text x="0" y="13" class="dam">F (%)</text>`;
  for (let v = 0; v <= max; v += max > 40 ? 10 : 5) s += `<line class="${v ? 'ke' : 'truc'}" x1="${l}" x2="${W - p}" y1="${Y(v)}" y2="${Y(v)}"/><text x="${l - 7}" y="${Y(v) + 4}" text-anchor="end">${v}</text>`;
  for (const M of [3, 7, 15, 31, 63, 120, 496]) s += `<line class="truc" x1="${X(M)}" x2="${X(M)}" y1="${Y(0)}" y2="${Y(0) + 5}"/><text x="${X(M)}" y="${Y(0) + 18}" text-anchor="middle">${M}</text>`;
  s += `<text x="${(l + W - p) / 2}" y="${H - 6}" text-anchor="middle">Số trận phải đá, thang logarit</text>`;
  const can = [], tat = THE.map(tt => CO.map(m => ({ m, tt, x: X(soTran(m, tt)), y: Y(soF(m, tt, kb5)) })));
  tat.forEach(c => { s += `<path d="M${c.map(q => `${q.x.toFixed(1)} ${q.y.toFixed(1)}`).join('L')}" fill="none" stroke="var(--${c[0].tt})" stroke-width="${dayNet[c[0].tt]}" stroke-dasharray="${netDut[c[0].tt]}" stroke-linejoin="round"/>`; });
  const chon = tat.map(c => c.find(q => q.m === n)).sort((a, q) => a.x - q.x); s += `<path d="M${chon.map(q => `${q.x.toFixed(1)} ${q.y.toFixed(1)}`).join('L')}" fill="none" stroke="var(--chu)" stroke-width="2.4" stroke-dasharray="1 5.5" stroke-linecap="round"/>`;
  const diem = tat.flat(), doan = [...tat, chon].flatMap(c => c.slice(1).map((q, i) => [[c[i].x, c[i].y], [q.x, q.y]])); diem.forEach(q => can.push([q.x - 8, q.y - 8, q.x + 8, q.y + 8]));
  const nhan = datNhan([...chon, ...diem.filter(q => q.m !== n)].map(q => { const c = q.m === n, so1 = c && !hep, chu = so1 ? phanTram(q.m, q.tt, kb5) : String(q.m); return { ...q, c, chu, w: chu.length * (c ? 7.9 : 7.4) + 2, h: c ? 14 : 13 }; }), doan, can, [l + 1, t, W, Y(0) - 1]);
  diem.forEach(q => s += `<g role="button" tabindex="0" data-goc="${q.m}|${q.tt}|${kb5}" aria-label="${hoa(GON[q.tt])} ${q.m} đội, F ${phanTram(q.m, q.tt, kb5)}"><circle cx="${q.x}" cy="${q.y}" r="17" fill="transparent"/><g fill="var(--${q.tt})" stroke="var(--${q.m === n ? 'chu' : 'the'})" stroke-width="${q.m === n ? 2 : 1.5}">${hinhDiem[q.tt](q.x, q.y)}</g></g>`);
  nhan.forEach(q => s += `<text x="${q.cx.toFixed(1)}" y="${(q.cy + 4.6).toFixed(1)}" text-anchor="middle" pointer-events="none" class="vien-chu${q.c ? ' dam' : ''}" ${q.c ? `style="fill:var(--${q.tt}-c);font-size:13.5px"` : ''}>${q.chu}</text>`);
  hop.innerHTML = (hep ? `<div class="chu-giai xa">${THE.map(tt => `<span data-tt="${tt}">${gl(tt)}<b>${phanTram(n, tt, kb5)}</b></span>`).join('')}</div>` : '') + s + '</svg>'; $('#chu5').textContent = `Số nhỏ cạnh điểm là số đội. Đường chấm nối ba thể thức của giải ${n} đội${hep ? ', số % ghi ở phía trên' : ''}.`;
}
function veRung() { // hiệu F của hai thể thức liền nhau, đủ 18 phép so của GT1, chia theo kịch bản
  const rong = innerWidth >= 900, hop = $('#rung'), bang = k => { const ds = [8, 16, 32].flatMap(n => [['BLT', 'LTT'], ['VT', 'BLT']].map(([a, b]) => ({ n, a, b, them: soTran(n, a) - soTran(n, b), ...soSanh(n, k, a, b) }))), m = mienHieu(ds);
    return `<div><div class="rung">${ds.map((x, i) => `${i % 2 ? '' : `<div class="nhom-h">${hinhDoi(x.n)}${x.n} đội</div>`}<div class="hg"><span class="nh" title="${hoa(GON[x.a])} so với ${GON[x.b]}"><span data-tt="${x.a}" style="color:var(--mc)">${gl(x.a)}</span>−<span data-tt="${x.b}" style="color:var(--mc)">${gl(x.b)}</span><em>+${x.them} trận</em></span>${trucHieu(x.d, x.h, m, x.dau)}<span class="so-h">${x.hieu}${DAU[x.dau]}</span></div>`).join('')}<div class="hg truc-r"><span></span><div class="truc0-chu" style="--x0:${(-m[0] / (m[1] - m[0])).toFixed(4)}"><span class="k0">0</span></div><span class="so-h">hơn, điểm %</span></div></div></div>`; };
  hop.innerHTML = rong ? Object.keys(KB).map(k => `<div><div class="dau-kb">${hinhSuc(k)}${k}, ${KB[k].toLowerCase()}</div>${bang(k)}</div>`).join('') : `<div class="loc" id="loc6" role="group" aria-label="Kịch bản"></div>${bang(kb5)}`; if (!rong) nutKB($('#loc6'), kb5);
}

/* ===== 9. MỤC NGHIÊN CỨU ===== */
const GTS = { GT1: 'Vòng tròn hơn chia bảng, chia bảng hơn loại trực tiếp', GT2: 'Thực lực càng chênh, vòng tròn càng hơn loại trực tiếp', GT3: 'Tăng từ 4 lên 32 đội thì cả ba thể thức đều kém công bằng đi', GT4: 'Bằng điểm thì đá play-off công bằng hơn bốc thăm' };
DL.kl.forEach((g, i) => { $(`#g${i + 1}`).innerHTML = `<span class="ma" aria-label="Giả thuyết ${i + 1}">${i + 1}</span><h3>${GTS[g.ma]}</h3><span class="kl ${g.c ? 'bb' : g.h ? 'mp' : 'uh'}">${g.kl}</span>`; $(`#c${i + 1}`).innerHTML = `<b>${DAU['✓']}${g.t}</b><b>${DAU['?']}${g.h}</b><b>${DAU['✗']}${g.c}</b><span>trong ${g.n} phép so đặt trước</span>`; });
$('#hinh-gt1').innerHTML = `<div class="chu-giai" style="margin-top:9px">${['VT', 'BLT', 'LTT'].map(tt => `<span data-tt="${tt}">${gl(tt)}${hoa(GON[tt])}</span>`).join('')}</div><table class="ma-tran"><tr><td style="background:none"></td>${Object.keys(KB).map(k => `<th scope="col">${hinhSuc(k)}${KB[k]}</th>`).join('')}</tr>${[8, 16, 32].map(n => `<tr><th scope="row">${hinhDoi(n)}${n} đội</th>${Object.keys(KB).map(k => `<td>${[['VT', 'BLT'], ['BLT', 'LTT']].map(([a, b]) => { const g = DL.gt1[`${n}|${k}|${a}>${b}`]; return `<span class="cap" title="${hoa(GON[a])} hơn ${GON[b]}: ${g[0]} điểm %"><span data-tt="${a}" style="color:var(--mc)">${gl(a)}</span>&gt;<span data-tt="${b}" style="color:var(--mc)">${gl(b)}</span>${DAU[g[1]]}</span>`; }).join('')}</td>`).join('')}</tr>`).join('')}</table><p class="ghi">Hai dấu ? là chia bảng so với loại trực tiếp khi các đội ngang tài.</p>`;
function veGT2(them = 0) { // mức hơn của vòng tròn so với loại trực tiếp, xếp kịch bản theo độ chênh tăng dần
  const hop = $('#hinh-gt2'), W = Math.max(240, hop.clientWidth), H = (W < 480 ? 224 : 214) + them, t = 24, b = 58, nhom = [8, 16, 32], ks = ['K3', 'K1', 'K2'], rn = (W - 8) / 3, rc = Math.min(40, rn / 3.7), Y = v => t + (1 - v / 42) * (H - t - b), mau = ['var(--b1)', 'var(--b2)', 'var(--b3)'];
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Mức hơn của vòng tròn so với loại trực tiếp"><text x="0" y="12">Vòng tròn hơn loại trực tiếp, điểm %</text><line class="truc" x1="0" x2="${W}" y1="${Y(0)}" y2="${Y(0)}"/>`;
  nhom.forEach((n, i) => { const x0 = 4 + rn * i + (rn - rc * 3 - 10) / 2; ks.forEach((k, j) => { const v = so(DL.gt2[n][k]), x = x0 + j * (rc + 5); s += `<rect x="${x}" y="${Y(v)}" width="${rc}" height="${Y(0) - Y(v)}" rx="3" fill="${mau[j]}" stroke="var(--the)" stroke-width=".5"/><text x="${x + rc / 2}" y="${Y(v) - 6}" text-anchor="middle" class="dam" style="fill:var(--chu);font-size:13px">${DL.gt2[n][k]}</text><text x="${x + rc / 2}" y="${Y(0) + 16}" text-anchor="middle">${k}</text>`; }); s += `<text x="${4 + rn * (i + .5)}" y="${Y(0) + 37}" text-anchor="middle" class="dam" style="fill:var(--chu);font-size:13.5px">${n} đội</text>`; });
  hop.innerHTML = s + `<text x="${W / 2}" y="${H - 3}" text-anchor="middle">K3 ngang tài, K1 chênh đều, K2 một đội vượt trội</text></svg>`;
}
function veHinh3(them = 0) { // Fc theo số đội
  const hop = $('#hinh3'), W = Math.max(240, hop.clientWidth), H = (W < 480 ? 232 : 220) + them, l = 34, p = 108, t = 14, b = 30, X = i => l + 14 + (W - l - p - 14) * i / 3, max = kb3 === 'K3' ? .06 : .7, Y = v => t + (1 - Math.max(0, v) / max) * (H - t - b); nutKB($('#loc3'), kb3);
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Chỉ số Fc theo số đội, kịch bản ${kb3}">`;
  for (const v of kb3 === 'K3' ? [0, .02, .04, .06] : [0, .2, .4, .6]) s += `<line class="${v ? 'ke' : 'truc'}" x1="${l}" x2="${W - p + 8}" y1="${Y(v)}" y2="${Y(v)}"/><text x="${l - 7}" y="${Y(v) + 4}" text-anchor="end">${v ? vn(v, kb3 === 'K3' ? 2 : 1) : 0}</text>`;
  CO.forEach((n, i) => s += `<text x="${X(i)}" y="${H - 8}" text-anchor="middle" class="dam">${W < 310 ? n : n + ' đội'}</text>`);
  const fc = (n, tt) => (DL.o[`${n}|${tt}|${kb3}`].f - 1 / n) / (1 - 1 / n), cuoi = [];
  for (const tt of THE) { const q = CO.map((n, i) => [X(i), Y(fc(n, tt))]); s += `<path d="M${q.map(a => a.join(' ')).join('L')}" fill="none" stroke="var(--${tt})" stroke-width="${dayNet[tt]}" stroke-dasharray="${netDut[tt]}" stroke-linejoin="round"/><g fill="var(--${tt})" stroke="var(--the)" stroke-width="1.5">${q.map(a => hinhDiem[tt](a[0], a[1])).join('')}</g>`; cuoi.push({ tt, y: q[3][1] }); if (tt === 'VT' && kb3 === 'K2') CO.forEach((n, i) => s += `<text x="${X(i)}" y="${q[i][1] + (i ? -12 : 23)}" text-anchor="middle" class="dam vien-chu" style="fill:var(--VT-c);font-size:13px">${DL.o[`${n}|VT|K2`].Fc}</text>`); }
  cuoi.sort((a, c) => a.y - c.y); for (let i = 1; i < 3; i++) if (cuoi[i].y - cuoi[i - 1].y < 17) cuoi[i].y = cuoi[i - 1].y + 17; const du = cuoi[2].y - Y(0); if (du > 4) cuoi.forEach(c => c.y -= du - 4);
  cuoi.forEach(c => s += `<text x="${X(3) + 13}" y="${c.y + 4}" class="dam" style="fill:var(--${c.tt}-c)">${hoa(GON[c.tt])}</text>`); hop.innerHTML = s + '</svg>';
  $('#chu3').innerHTML = kb3 === 'K2' ? 'Có một đội vượt trội thì vòng tròn đi lên, trái dự đoán. Cách nhóm hiểu, chưa kiểm định riêng: đội mạnh đá 31 trận thay vì 3 trận nên một trận thua ít ảnh hưởng hơn. Trục đứng là F<sub>c</sub>, tức F sau khi trừ may rủi.' : `Cả ba đường đi xuống, đúng dự đoán.${kb3 === 'K1' ? ' Nhưng chia bảng giảm nhiều hơn loại trực tiếp, trái dự đoán.' : ''} Trục đứng là F<sub>c</sub>, tức F sau khi trừ may rủi.`;
}
/* Trên máy tính: ô bên cạnh cao hơn thì vẽ lại hình cao thêm cho đầy ô */
function vuaCao(hop, veHinh) { veHinh(0); if (innerWidth < 900) return; const o = hop.closest('.the'), du = Math.floor(o.getBoundingClientRect().bottom - parseFloat(getComputedStyle(o).paddingBottom) - o.lastElementChild.getBoundingClientRect().bottom - 2); if (du > 5) veHinh(Math.min(du, 170)); }
const thanhNgang = (bieu, ten, f, chu, tran, chon) => `<div class="hang${chon ? ' chon3' : ''}"><span>${ic(bieu)}${ten}</span><span><i style="width:calc((100% - 48px) * ${(f * 100 / tran).toFixed(4)})"></i>${chu}</span></div>`;
$('#po').innerHTML = Object.keys(DL.tn1).map(c => { const d = DL.tn1[c], g = DL.gt4[c], tt = c.split(' ')[0]; return `<div><h4 data-tt="${tt}"><span style="color:var(--mc)">${gl(tt)}</span>${c.replace('VT', 'Vòng tròn').replace('BLT', 'Chia bảng')}<span class="tru-nhat">+${g[0]} ${DAU[g[1]]}</span></h4>${thanhNgang('xucxac', 'Bốc thăm', d.L1.f, d.L1.F, 48)}${thanhNgang('kieu', 'Đối đầu', d.L2.f, d.L2.F, 48)}${thanhNgang('coi', 'Play-off', d.L3.f, d.L3.F, 48, 1)}</div>`; }).join('') + '<p class="ghi">F (%) ở K1, mỗi thanh 20 000 mùa. Đối đầu so với bốc thăm: chưa phân biệt được ở cả ba.</p>';
$('#hat').innerHTML = `<div>${hinhNhanh()}</div><div><h4 data-tt="LTT"><span style="color:var(--mc)">${gl('LTT')}</span>Loại trực tiếp 8 đội, K1<span class="tru-nhat">+${DL.tn2.hieu[0]} ${DAU['✓']}</span></h4>${thanhNgang('xucxac', 'Bốc thăm', DL.tn2.S0.f, DL.tn2.S0.F, 30)}${thanhNgang('buc', 'Hạt giống', DL.tn2.S1.f, DL.tn2.S1.F, 30, 1)}</div><p class="ghi">Không thêm trận nào. Mô phỏng xếp đúng theo thực lực; ngoài đời xếp theo thành tích năm trước chỉ gần đúng, nên mức tăng có thể nhỏ hơn.</p>`;
function hinhNhanh() { // nhánh đấu 8 đội đã xếp hạt giống: 1-8, 4-5 bên trái; 2-7, 3-6 bên phải
  const W = 340, H = 128, o = (x, y, h) => `<rect x="${x}" y="${y}" width="30" height="24" rx="7" fill="${h < 3 ? 'var(--vang)' : 'var(--hoi-n)'}" ${h < 3 ? 'stroke="var(--vang-v)" stroke-width="1.5"' : ''}/><text x="${x + 15}" y="${y + 17}" text-anchor="middle" class="dam" style="fill:${h < 3 ? '#3A2600' : 'var(--chu)'};font-size:15.5px">${h}</text>`; const ys = [2, 32, 72, 102];
  return `<div class="hinh"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Nhánh đấu 8 đội đã xếp hạt giống, đội 1 và đội 2 nằm ở hai nhánh khác nhau" style="max-width:380px;margin:0 auto">${[1, 8, 4, 5].map((h, i) => o(2, ys[i], h)).join('')}${[2, 7, 3, 6].map((h, i) => o(W - 32, ys[i], h)).join('')}<path d="M34 14h26v30H34M34 84h26v30H34M60 29h34v70H60M94 64h34M${W - 34} 14h-26v30h26M${W - 34} 84h-26v30h26M${W - 60} 29h-34v70h34M${W - 94} 64h-34" fill="none" stroke="var(--vien2)" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/><g transform="translate(${W / 2 - 26} 38)"><circle cx="26" cy="26" r="25" fill="var(--navy)"/><svg x="12" y="12" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#FFC01F" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><use href="#i-cup"/></svg></g></svg></div>`;
}

/* ===== 10. SỐ LIỆU GỐC CỦA MỘT Ô ===== */
/* Tỉ lệ cộng dồn theo số mùa, đếm từ tệp gốc; dải nhạt là khoảng 95% quanh kết quả cuối */
function veHoiTu(hop, khoa, cao = 200) {
  const o = DL.o[khoa], N = o.N, moc = DL.moc[N], f = o.dem[0] / N, W = Math.max(240, hop.clientWidth), H = cao, l = 38, p = 10, t = 14, b = 38, h = x => 1.96 * Math.sqrt(f * (1 - f) / x), le = o.luy.map((x, i) => x / moc[i]), y0 = Math.max(0, Math.min(f - h(20) * 1.02, ...le)), y1 = Math.min(1, Math.max(f + h(20) * 1.02, ...le)), X = x => l + Math.log(x / 20) / Math.log(N / 20) * (W - l - p), Y = v => t + (1 - (Math.min(y1, Math.max(y0, v)) - y0) / (y1 - y0)) * (H - t - b);
  const buoc = [.05, .1, .2].find(s => (y1 - y0) / s <= 4.6) || .2; let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Tỉ lệ đội mạnh nhất vô địch tính dồn, từ 20 đến ${nghin(N)} mùa">`;
  s += `<path d="M${moc.map(x => `${X(x).toFixed(1)} ${Y(f + h(x)).toFixed(1)}`).join('L')}L${[...moc].reverse().map(x => `${X(x).toFixed(1)} ${Y(f - h(x)).toFixed(1)}`).join('L')}Z" fill="var(--BLT-n)" stroke="var(--BLT)" stroke-width="1"/>`;
  for (let v = Math.ceil(y0 / buoc) * buoc; v <= y1 + 1e-9; v += buoc) s += `<line class="ke" x1="${l}" x2="${W - p}" y1="${Y(v)}" y2="${Y(v)}"/><text x="${l - 6}" y="${Y(v) + 4}" text-anchor="end">${Math.round(v * 100)}%</text>`;
  s += `<line x1="${l}" x2="${W - p}" y1="${Y(f)}" y2="${Y(f)}" stroke="var(--vang-v)" stroke-width="2" stroke-dasharray="6 4"/><line class="truc" x1="${l}" x2="${W - p}" y1="${H - b}" y2="${H - b}"/>`;
  for (const x of [20, 100, 1000, 10000, N]) if (x === N || X(N) - X(x) > 72) s += `<line class="truc" x1="${X(x)}" x2="${X(x)}" y1="${H - b}" y2="${H - b + 5}"/><text x="${X(x)}" y="${H - b + 18}" text-anchor="${x === N ? 'end' : 'middle'}">${nghin(x)}</text>`;
  s += `<path d="M${moc.map((x, i) => `${X(x).toFixed(1)} ${Y(o.luy[i] / x).toFixed(1)}`).join('L')}" fill="none" stroke="var(--navy-c)" stroke-width="2.6" stroke-linejoin="round"/><circle cx="${X(N)}" cy="${Y(f)}" r="5.5" fill="var(--vang)" stroke="var(--navy-c)" stroke-width="2"/><text x="${X(N) - 2}" y="${Y(f) - 12}" text-anchor="end" class="dam vien-chu" style="fill:var(--chu);font-size:14px">${o.f3}%</text><text x="${(l + W - p) / 2}" y="${H - 4}" text-anchor="middle">Số mùa đã chạy, thang logarit</text>`;
  hop.innerHTML = s + '</svg>';
}
const HANG_CHU = '0123456789abcdefghijklmnopqrstuvwxyz';
function moGoc(khoa) {
  const [ns, tt, kb] = khoa.split('|'), n = +ns, o = DL.o[khoa], c = chuF(n, tt, kb), h = 1.96 * Math.sqrt(o.f * (1 - o.f) / o.N), dau = [...o.dau].map(x => HANG_CHU.indexOf(x)), max = Math.max(...o.dem), so1 = dau.filter(x => x === 1).length;
  $('#goc-dau').dataset.tt = tt; $('#goc-hinh').setAttribute('href', `#tt-${tt}`); $('#goc-ten').textContent = `${hoa(GON[tt])}, ${n} đội, ${KB[kb].toLowerCase()} (${kb})`;
  const d = n === 4 ? [['Cách tính F', 'Liệt kê đủ các khả năng, không có sai số mô phỏng'], ['F<sub>c</sub>, tính từ F ở trên', o.FcCx], ['Mô phỏng để đối chiếu', `${o.f3}%, khoảng tin cậy 95% từ ${o.duoi}% đến ${o.tren}%. ${o.ngoai ? 'Khoảng này hụt, không chứa số chính xác. Trong 12 ô cỡ 4 đội chỉ có 1 ô như vậy, mức cho phép là 2 ô (KC9).' : 'Khoảng này chứa số chính xác.'}`]]
    : [['F trước khi làm tròn', `${o.f3}%`], ['Khoảng tin cậy 95%', `${o.duoi}% đến ${o.tren}%`], ['Tính lại sai số trên máy này', `1,96 × √(f(1 − f)/N) = ${vn(h, 4)}, tức ${vn(h * 100, 2)} điểm %`], ['F<sub>c</sub>, sau khi trừ may rủi 1/' + n, o.Fc]];
  d.push(['Số trận mỗi mùa', soTran(n, tt)], ['Hạng trung bình của nhà vô địch', o.R], ['Mùa phải dùng luật phụ khi bằng điểm', tt === 'LTT' ? 'Không có, loại trực tiếp không tính điểm' : `${o.tau}%`], ['Số mùa mô phỏng', `${nghin(o.N)}${o.N === 50000 ? ' (chạy thêm vì sát nút)' : ''}`], ['Mã khởi tạo ngẫu nhiên (seed)', o.seed], ['Ô số', `${o.k} trong Bảng 4 của báo cáo`], ['Tệp gốc', `<span class="ma-chu">${o.tep}</span>`], ['Mã SHA-256', `<span class="ma-chu">${o.ma}</span>`]);
  $('#goc-trong').innerHTML = gan(`<div data-tt="${tt}"><p class="goc-so"><b>${c.f}%</b><span>${c.h ? `± ${c.h} điểm %` : 'tính chính xác'}, theo Bảng 7</span></p>
    <h3>${ic('buc')}Đội hạng mấy vô địch?</h3><div class="hang-cot" role="img" aria-label="Đội mạnh nhất vô địch ${o.f3}% số mùa">${o.dem.map((x, i) => `<div class="${i ? '' : 'm'}">${n <= 8 ? `<span>${vn(x / o.N * 100, x / o.N < .0995 ? 1 : 0)}</span>` : ''}<i style="height:${(x / max * 74).toFixed(1)}%"></i><span>${n <= 8 || !i || (i + 1) % (n / 8) === 0 ? i + 1 : '\u00a0'}</span></div>`).join('')}</div><p class="ghi" style="margin-top:3px">% số mùa, đội 1 mạnh nhất. Đếm trong cả ${nghin(o.N)} mùa.</p>
    <h3>${ic('tang')}Chạy càng nhiều mùa, tỉ lệ càng ổn</h3><div class="hinh" id="goc-ht"></div></div>
    <div><h3>${ic('luoi')}100 mùa đầu tiên trong tệp</h3><div class="mua100" role="img" aria-label="Hạng của nhà vô địch trong 100 mùa đầu, ${so1} mùa đội mạnh nhất vô địch">${dau.map(x => `<span${x === 1 ? ' class="m"' : ''}>${x}</span>`).join('')}</div><p class="ghi" style="margin-top:6px">Mỗi ô là một mùa, số trong ô là hạng của đội vô địch. Đội mạnh nhất vô địch ${so1} mùa trong 100 mùa này, còn cả tệp là ${o.f3}%. Chỉ chạy 100 mùa thì sai số tới ± ${vn(1.96 * Math.sqrt(o.f * (1 - o.f) / 100) * 100, 1)} điểm %.</p>
    <h3>${ic('van')}Thông số và mã tệp</h3><table class="goc"><tbody>${d.map(([a, b]) => `<tr><th scope="row">${a}</th><td>${b}</td></tr>`).join('')}</tbody></table></div><p class="ghi ca" style="margin-top:12px">Ba hình ở trên đếm thẳng từ tệp gốc đã đóng băng, không nằm trong báo cáo. Tệp gốc ở kho QR 1.</p>`);
  moHop('hop-goc'); veHoiTu($('#goc-ht'), khoa, 180);
}

/* ===== 11. MỤC KIỂM CHỨNG ===== */
const KT = [['van', 'Danh mục', 'trùng mã in trên poster'], ['tep', '12 tệp', 'trùng mã trong danh mục'], ['bang', '36 số F', 'trùng từng chữ số Bảng 7'], ['can', '18 dấu', 'trùng tệp GT1 gốc'], ['dich', '36 khoảng', 'tin cậy, tính lại tại máy này'], ['cot', '36 hình', 'khớp tỉ lệ và hạng trung bình']];
const veKT = () => { $('#kt5').innerHTML = KT.map(([b, t, c], i) => `<li id="kt-${i}">${ic(b)}<b>${t}</b><span>${c}</span></li>`).join(''); };
const docCSV = chu => { const o = []; let d = [], x = '', n = false; for (const c of chu.replace(/^\uFEFF/, '').replace(/\r/g, '') + '\n') { if (n) { if (c === '"') n = false; else x += c; } else if (c === '"') n = true; else if (c === ',') { d.push(x); x = ''; } else if (c === '\n') { d.push(x); x = ''; if (d.length > 1) o.push(d); d = []; } else x += c; } const [t, ...r] = o; return r.map(h => Object.fromEntries(t.map((k, i) => [k, h[i]]))); };
async function kiemTra() {
  const ra = $('#kt-ra'), nut = $('#nut-kt'); veKT(); ra.innerHTML = '';
  if (!(window.crypto && crypto.subtle) || location.protocol === 'file:') { ra.innerHTML = '<p class="kt-tong hong">Trang đang mở từ tệp trên máy nên trình duyệt không cho đọc các tệp số liệu. Mở trang qua địa chỉ https để kiểm tra.</p>'; return null; }
  nut.disabled = true; let tot = true, i = 0; const cham = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 230, nghi = () => new Promise(x => setTimeout(x, cham));
  const chay = () => { const o = $(`#kt-${i}`); if (o) o.classList.add('chay'); }, ghi = (ok, dem, chu) => { const o = $(`#kt-${i++}`); o.className = ok ? 'dat' : 'hong'; o.querySelector('b').textContent = dem; o.insertAdjacentHTML('beforeend', `<span class="bt">${DAU_(ok ? 't' : 'c', ok ? 'tich' : 'sai', ok ? 'đạt' : 'không đạt')}</span>`); if (chu) o.insertAdjacentHTML('beforeend', `<span class="ma-chu">${chu}</span>`); tot = tot && ok; };
  const ma = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map(x => x.toString(16).padStart(2, '0')).join('');
  const tai = async t => { const r = await fetch('du_lieu/' + t); if (!r.ok) throw new Error(t); return r.arrayBuffer(); }, chu = b => new TextDecoder('utf-8').decode(b);
  try {
    chay(); const bDM = await tai(DL.tep[0].ten), mDM = await ma(bDM), dm = Object.fromEntries(docCSV(chu(bDM)).map(r => [r.tep, r.sha256])); await nghi(); ghi(mDM === DL.ma, `${Object.keys(dm).length} tệp`, `${mDM.slice(0, 8)}…${mDM.slice(-4)}`);
    chay(); const kho = {}; let dung = 0; for (const t of DL.tep.slice(1)) { const b = await tai(t.ten), m = await ma(b); kho[t.ten] = docCSV(chu(b)); dung += m === dm[t.duong]; } await nghi(); ghi(dung === 12, `${dung}/12`);
    chay(); let k = 0; kho['BangVIIf_TraCuu.csv'].forEach(r => Object.keys(KB).forEach(q => { const h = chuF(+r['Số đội'], r['Thể thức'], q), v = h.h ? `${h.f} ± ${h.h}` : `${h.f} (chính xác)`; k += v === r[`F (%) ${q}`].trim() && soTran(+r['Số đội'], r['Thể thức']) === +r['Số trận M']; })); await nghi(); ghi(k === 36, `${k}/36`);
    chay(); let g = 0; kho['GT1.csv'].forEach(r => { const m = r.phep_so.match(/(K\d) · (\d+) đội: F_(\w+) > F_(\w+)/), v = DL.gt1[`${m[2]}|${m[1]}|${m[3]}>${m[4]}`]; g += v[0].replace('−', '-') + ' điểm %' === r['d ± h'] && v[1] === r.dau; }); await nghi(); ghi(g === 18, `${g}/18`);
    const th = kho['TongHop_36o_KetLuan.csv']; chay(); let e = 0; th.forEach(r => { const f = +r.f, N = +r.N, n = +r.n, h = 1.96 * Math.sqrt(f * (1 - f) / N); e += Math.abs(f - h - r.KTC_duoi) < 1e-9 && Math.abs(f + h - r.KTC_tren) < 1e-9 && Math.abs((f - 1 / n) / (1 - 1 / n) - r.Fc) < 1e-9; }); await nghi(); ghi(e === 36, `${e}/36`);
    chay(); let z = 0; th.forEach(r => { const o = DL.o[`${r.n}|${r.the_thuc}|${r.kich_ban}`], N = o.dem.reduce((a, x) => a + x, 0), R = o.dem.reduce((a, x, i) => a + x * (i + 1), 0) / N; z += N === +r.N && Math.abs(o.dem[0] / N - r.f) < 1e-9 && Math.abs(R - r.Rtb) < 1e-9 && o.luy[o.luy.length - 1] === o.dem[0]; }); await nghi(); ghi(z === 36, `${z}/36`);
  } catch (loi) { if (i < 6) ghi(false, 'Không tải được', String(loi.message).replace(/[<>&]/g, '')); }
  ra.innerHTML = `<p class="kt-tong ${tot ? 'dat' : 'hong'}">${ic(tot ? 'khien' : 'cam')}${tot ? 'Đạt. Số trên trang này khớp kho đóng băng ngày 05/12/2026.' : 'Có mục không khớp. Không dùng số trên trang này cho đến khi tìm ra nguyên nhân.'}</p>`; nut.disabled = false; return tot;
}
/* Độ lệch của mô phỏng so với giá trị đúng, tính bằng số lần sai số chuẩn. Trong dải ±1,96 là khớp ở mức 95%. */
function veKC(them = 0) {
  const hop = $('#hinh-kc'), W = Math.max(240, hop.clientWidth), nhom = [['KC1', 'Một trận'], ['KC3', 'Loại TT 4 đội'], ['KC4', 'Mọi đội ngang sức'], ['KC6', 'Vòng tròn 4 đội'], ['KC7', 'Loại TT 8 đội'], ['KC9', 'Cỡ 4 đội']], l = W < 400 ? 112 : 138, r = 8, hg = 37 + Math.floor(them / 6), t = 6, b = 40, H = t + hg * nhom.length + b, X = z => l + (Math.max(-3, Math.min(3, z)) + 3) / 6 * (W - l - r);
  let s = `<svg viewBox="0 0 ${W} ${H}" role="group" aria-label="28 phép so mô phỏng với giá trị đúng"><rect x="${X(-1.96)}" y="${t}" width="${X(1.96) - X(-1.96)}" height="${hg * nhom.length}" fill="var(--tich-n)"/><line x1="${X(0)}" x2="${X(0)}" y1="${t}" y2="${t + hg * nhom.length}" stroke="var(--tich)" stroke-width="2"/>${[-1.96, 1.96].map(z => `<line x1="${X(z)}" x2="${X(z)}" y1="${t}" y2="${t + hg * nhom.length}" stroke="var(--tich)" stroke-width="1.2" stroke-dasharray="4 4"/>`).join('')}`;
  nhom.forEach(([ma, ten], i) => { const y = t + hg * (i + .5), ds = DL.kc.filter(k => k.ma === ma).sort((a, c) => a.z - c.z); s += `<line class="ke" x1="0" x2="${W}" y1="${t + hg * (i + 1)}" y2="${t + hg * (i + 1)}"/><g role="button" tabindex="0" data-kc="${ma}" aria-label="Xem ${ma}, ${ten}"><rect x="0" y="${t + hg * i}" width="${W}" height="${hg}" fill="transparent"/><text x="0" y="${y - 2}" class="dam" style="fill:var(--chu);font-size:13px">${ma}</text><text x="0" y="${y + 13}">${ten}</text>`; let truoc = -9, bac = 0; ds.forEach(k => { const x = X(k.z); bac = x - truoc < 12.5 ? bac + 1 : 0; truoc = x; s += `<circle cx="${x.toFixed(1)}" cy="${y + [0, -9, 9][bac % 3]}" r="5.6" fill="${k.dat ? 'var(--tich)' : 'var(--vang)'}" stroke="${k.dat ? 'var(--the)' : 'var(--chu)'}" stroke-width="${k.dat ? 1.2 : 2}"><title>${k.ten}: ${k.x}, giá trị đúng ${k.c}</title></circle>`; }); s += '</g>'; });
  const y = t + hg * nhom.length; hop.innerHTML = s + `<text x="${X(-1.96)}" y="${y + 16}" text-anchor="middle">−1,96</text><text x="${X(0)}" y="${y + 16}" text-anchor="middle" class="dam">0</text><text x="${X(1.96)}" y="${y + 16}" text-anchor="middle">1,96</text><text x="${(l + W) / 2}" y="${y + 34}" text-anchor="middle">Độ lệch, số lần sai số chuẩn</text></svg>`;
  $('#chu-kc').innerHTML = gan('Dải xanh là vùng khớp ở mức 95%. Với 28 phép so, dự kiến 1 đến 2 chấm rơi ra ngoài; thực tế có 2 chấm vàng: chia bảng 8 đội ở KC4 (chạy lại một lần thì đạt) và chia bảng 4 đội, K1 ở KC9.');
}
const KC9 = [['KC1', 'can', 'Một trận', 'Đội sức 1,0 gặp đội sức 0,9. Lý thuyết cho 0,5263.', '0,5239 [0,5169; 0,5308]'], ['KC2', 'vuong', 'Đội cực mạnh', 'Đội 1 có s = 1000, giải 8 đội, ba thể thức. Cần F từ 0,99.', '0,9981; 0,9996; 0,9986'], ['KC3', 'but', 'Tính tay', 'Loại trực tiếp 4 đội, K1. Tính tay bằng Toán 11 ra 0,4207.', '0,4208 [0,4140; 0,4276]'], ['KC4', 'bang-nhau', 'Mọi đội ngang sức', '12 ô, cần F = 1/n. Cho phép tối đa 2 ô chạy lại một lần.', '11 ô đạt ngay, 1 ô chạy lại thì đạt'], ['KC5', 'dem', 'Đếm số trận', 'Đếm số trận của 5 550 000 mùa giải.', '0 mùa sai'], ['KC6', 'mang', 'Đủ 64 khả năng', 'Vòng tròn 4 đội, K1, liệt kê đủ 64 khả năng ra 0,4207.', '0,4216 [0,4148; 0,4284]'], ['KC7', 'tron', '40 320 cách bốc', 'Loại trực tiếp 8 đội, K1, xét đủ 40 320 cách bốc thăm ra 0,2358.', '0,2350 [0,2291; 0,2409]'], ['KC8', 'lap', 'Chạy hai đợt', 'Bốn cặp ô chạy ở hai đợt khác nhau. Cho phép tối đa 1 cặp lệch rõ.', '0 cặp lệch'], ['KC9', 'dich', 'So số chính xác', '12 ô cỡ 4 đội so với giá trị chính xác. Cho phép tối đa 2 ô nằm ngoài khoảng.', '1 ô nằm ngoài']];
$('#kc9').innerHTML = KC9.map(([m, b, t]) => `<button type="button" data-kc="${m}">${DAU_('t', 'tich', 'đạt')}${ic(b)}<b>${m}</b>${t}</button>`).join('');
function moKC(ma) { const [m, b, t, d, k] = KC9.find(x => x[0] === ma), ds = DL.kc.filter(x => x.ma === ma); $('#kc-ten').textContent = `${m}. ${t}`; $('#kc-trong').innerHTML = gan(`<p>${d}</p><h3>${ic('dich')}Kết quả</h3><p><b>${k}</b></p>${ds.length > 1 ? `<table class="goc" style="margin-top:10px"><tbody>${ds.map(x => `<tr><th scope="row">${DAU_(x.dat ? 't' : 'h', x.dat ? 'tich' : 'sai', x.dat ? 'trong khoảng' : 'ngoài khoảng')} ${x.ten.replace(/ \(TN\d\)/, '').replace(/ · /g, ', ').replace('LTT', 'Loại trực tiếp').replace('BLT', 'Chia bảng').replace('VT', 'Vòng tròn')}</th><td>${x.x}<br><span style="font-weight:400">đúng: ${x.c}</span></td></tr>`).join('')}</tbody></table>` : ''}`); moHop('hop-kc'); }
/* Một trận theo mô hình Bradley–Terry */
const MAU_TRAN = [[10, 3, 'K1', 'gặp đội yếu nhất'], [18, 3, 'K2', 'gặp đội yếu nhất'], [18, 9, 'K2', 'gặp đội nhì'], [10, 8, 'K3', 'gặp đội yếu nhất']];
$('#mau-tran').innerHTML = MAU_TRAN.map(([a, b, k, t]) => `<button type="button" class="nut" data-tran="${a},${b}">${hinhSuc(k)}<span>${k}: ${t}</span></button>`).join('');
function veTran() { const a = +$('#s1').value / 10, b = +$('#s2').value / 10, p = a / (a + b); $('#s1-chu').textContent = vn(a, 1); $('#s2-chu').textContent = vn(b, 1); $('#xs').innerHTML = `<span class="a" style="width:${(p * 100).toFixed(1)}%">${vn(p * 100, 1)}%</span><span class="k">${vn(100 - p * 100, 1)}%</span>`; $('#ct-tran').innerHTML = `<span>p =</span> <span class="ps"><span>s<sub>1</sub></span><span>s<sub>1</sub> + s<sub>2</sub></span></span> <span>=</span> <span class="ps"><span>${vn(a, 1)}</span><span>${vn(a, 1)} + ${vn(b, 1)}</span></span> <span>= <b>${vn(p, 3)}</b></span>`; }
$('#ba-kich-ban').innerHTML = [['K1', '1,0 xuống 0,3'], ['K2', '1,8 rồi 0,9 xuống 0,3'], ['K3', '1,0 xuống 0,8']].map(([k, t]) => `<div><svg viewBox="0 0 120 80" aria-hidden="true"><line x1="2" x2="118" y1="78" y2="78" stroke="var(--vien2)" stroke-width="1.2"/>${[0, 1, 2, 3, 4, 5, 6, 7].map(i => `<rect x="${4 + i * 14.2}" y="${(78 - SUC[k](i) * 42).toFixed(1)}" width="11.4" height="${(SUC[k](i) * 42).toFixed(1)}" rx="2" fill="${i ? 'var(--thanh)' : 'var(--vang)'}" ${i ? '' : 'stroke="var(--vang-v)" stroke-width="1.2"'}/>`).join('')}</svg><b>${KB[k]}</b><span>${k}: ${t}</span></div>`).join('');
function veMucKiemChung() {
  vuaCao($('#hinh-kc'), veKC); const k = !S.khac && KB[S.kb] && traBang(S.n, S.quy, S.kb).chon ? `${S.n}|${traBang(S.n, S.quy, S.kb).chon.tt}|${S.kb}` : '8|BLT|K1', [n, tt, kb] = k.split('|'), o = DL.o[k], i = DL.moc[o.N].indexOf(103);
  $('#ten-ht').textContent = `${hoa(GON[tt])}, ${n} đội, ${KB[kb].toLowerCase()}: tỉ lệ đội mạnh nhất vô địch, tính dồn từng mùa.`;
  $('#chu-ht').innerHTML = gan(`Sau 103 mùa, tỉ lệ là ${vn(o.luy[i] / 103 * 100, 1)}%; chạy hết ${nghin(o.N)} mùa thì đứng ở ${o.f3}%. Dải xanh là vùng 95% quanh kết quả cuối, càng nhiều mùa càng hẹp. Đổi 5 bộ số ngẫu nhiên: 35/36 ô ổn định, không cặp nào đảo kết luận.`); vuaCao($('#hinh-ht'), x => veHoiTu($('#hinh-ht'), k, 214 + x));
}

/* ===== 12. HỘP THOẠI, THÔNG BÁO, MÃ QR, GỬI, IN ===== */
function moHop(id) { $$('dialog[open]').forEach(d => d.close()); if (id === 'hop-qr') veQR(); const h = $('#' + id); h.showModal ? h.showModal() : h.setAttribute('open', ''); h.querySelector('.hop-trong').scrollTop = 0; }
function bao(chu, nut, viec) { const b = $('#bao'), n = b.querySelector('button'); b.querySelector('span').textContent = chu; n.hidden = !nut; if (nut) { n.textContent = nut; n.onclick = viec; } b.classList.add('hien'); clearTimeout(bao.h); if (!nut) bao.h = setTimeout(() => b.classList.remove('hien'), 2600); }
function maQR(chu) { const q = qrcode(0, 'M'); q.addData(chu); q.make(); const n = q.getModuleCount(); let d = ''; for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) if (q.isDark(r, c)) d += `M${c + 4} ${r + 4}h1v1h-1z`; return `<svg viewBox="0 0 ${n + 8} ${n + 8}" shape-rendering="crispEdges" role="img" aria-label="Mã QR"><path fill="#fff" d="M0 0h${n + 8}v${n + 8}H0z"/><path d="${d}"/></svg>`; }
function veQR() { const d = diaChi(); $('#qr-hinh').innerHTML = maQR(d); $('#qr-dia-chi').textContent = d; }
$('#ho-so').innerHTML = HO_SO.map(([m, t, c, u], i) => `<li><a href="${u}" target="_blank" rel="noopener"><span class="bieu">${ic(['kho', 'sach', 'bang'][i])}</span><div class="qr">${maQR(u)}</div><b>${m}. ${t}</b><p>${c}</p><svg class="i ra" aria-hidden="true"><use href="#i-ra"/></svg></a></li>`).join('');
function tomTat() {
  const q = S.quy === VO_HAN ? 'không giới hạn số trận' : `tối đa ${S.quy} trận`;
  if (S.khac) {
    const k = tinhKhac(S.n, S.quy); if (!k.vuaL) return `Giải ${S.n} đội, ${q}: chưa đủ, cần ít nhất ${k.l} trận.`;
    if (k.chiL) return `Giải ${S.n} đội, ${q}: chỉ loại trực tiếp vừa quỹ (${k.l} trận). Nhóm DA01 đề xuất giữ loại trực tiếp và xếp hạt giống${k.thang ? `, ${k.thang} đội vào thẳng vòng sau` : ''}. Dự án chưa mô phỏng ${S.n} đội nên không có số F.`;
    return `Giải ${S.n} đội, ${q}: loại trực tiếp cần ${k.l} trận, vòng tròn cần ${nghin(k.v)} trận. Dự án DA01 chưa mô phỏng ${S.n} đội nên chỉ so số trận.`;
  }
  if (traBang(S.n, S.quy, 'K1').loai === 'quy-it') return `Giải ${S.n} đội, ${q}: chưa đủ, cần ít nhất ${S.n - 1} trận.`;
  if (S.kb === '?') return `Giải ${S.n} đội, ${q}: ` + Object.keys(KB).map(k => { const c = traBang(S.n, S.quy, k).chon; return `${KB[k].toLowerCase()} thì chọn ${GON[c.tt]} (${c.M} trận)`; }).join('; ') + '. Theo Bảng 7, dự án DA01.';
  const c = traBang(S.n, S.quy, S.kb).chon; return `Giải ${S.n} đội, ${q}, thực lực ${KB[S.kb].toLowerCase()}: nên chọn ${TEN[c.tt].toLowerCase()}, ${c.M} trận, F = ${phanTram(S.n, c.tt, S.kb)}. Theo Bảng 7, dự án DA01, Trường THPT Tứ Kiệt.`;
}
async function gui() {
  const d = { title: 'Tra cứu thể thức thi đấu', text: tomTat(), url: diaChi() };
  if (navigator.share && matchMedia('(pointer: coarse)').matches) { try { await navigator.share(d); return; } catch (e) { if (e.name === 'AbortError') return; } }
  const chu = `${d.text}\n${d.url}`;
  try { await navigator.clipboard.writeText(chu); bao('Đã sao chép kết quả và địa chỉ'); }
  catch (e) { const t = document.createElement('textarea'); t.value = chu; t.style.cssText = 'position:fixed;opacity:0'; document.body.append(t); t.select(); const ok = document.execCommand && document.execCommand('copy'); t.remove(); bao(ok ? 'Đã sao chép kết quả và địa chỉ' : 'Máy không cho sao chép. Dùng mã QR trong phần Thêm'); }
}
function vePhieu() {
  const { n, quy, kb } = S, q = quy === VO_HAN ? 'không giới hạn' : `${quy} trận`, nay = new Date().toLocaleDateString('vi-VN'), r = !S.khac && kb !== '?' ? traBang(n, quy, kb) : null, c = r && r.chon; let k = `<p>${tomTat()}</p>`, b = '';
  if (c) { const F = chuF(n, c.tt, kb), buoc = [`Lấy ba dòng ${n} đội của Bảng 7.`, quy === VO_HAN ? 'Không giới hạn số trận: giữ cả ba thể thức.' : r.bo.length ? `Quỹ ${quy} trận: bỏ ${r.bo.map(d => `${GON[d.tt]} (${d.M} trận)`).join(' và ')}.` : `Quỹ ${quy} trận: đủ cho cả ba thể thức.`, `Thực lực ${KB[kb].toLowerCase()}: xem cột ${kb}.`, cauLyDo(r, n, quy, kb)];
    k = `<div class="ket-in"><div><b>${TEN[c.tt]}</b><br>${c.M} trận, khoảng ${soNgay(c.M)} ngày nếu mỗi ngày ${S.nhip} trận<br>Khả năng đội mạnh nhất vô địch: <b>${F.f}%</b>${F.h ? ` (± ${F.h} điểm %)` : ' (tính chính xác)'}</div><div>${soDo(c.tt, n, '#555', '#000')}</div></div><h2>Lý do, theo quy tắc 4 bước</h2><ol>${buoc.map(x => `<li>${x}</li>`).join('')}</ol>`; }
  if (S.khac) {
    const x = tinhKhac(n, quy), so = M => M <= quy ? 'Vừa quỹ' : `Vượt ${nghin(M - quy)} trận`;
    if (x.chiL) k = `<div class="ket-in"><div><b>Giữ loại trực tiếp, xếp hạt giống</b><br>${x.l} trận, khoảng ${soNgay(x.l)} ngày nếu mỗi ngày ${S.nhip} trận${x.thang ? `<br>${x.thang} đội vào thẳng vòng sau, dành cho các đội hạt giống` : ''}</div><div>${soDo('LTT', n, '#555', '#000')}</div></div><p style="margin-top:2.5mm">Dự án chưa mô phỏng ${n} đội nên phiếu này không có số F. Đề xuất dựa trên số trận và kết quả xếp hạt giống đo ở giải 8 đội.</p>`;
    b = `<h2>Số trận của ba thể thức, giải ${n} đội</h2><table><tr><th>Thể thức</th><th>Số trận</th><th>So với quỹ ${q}</th></tr><tr${x.chiL ? ' class="chon-in"' : ''}><td>${TEN.LTT}</td><td>${x.l}</td><td>${so(x.l)}</td></tr>${n > 3 ? `<tr><td>${TEN.BLT}</td><td>trên ${x.g - 1}</td><td>${quy < x.g ? 'Vượt quỹ' : 'Chưa tính, tùy cách chia bảng'}</td></tr>` : ''}<tr><td>${TEN.VT}</td><td>${nghin(x.v)}</td><td>${so(x.v)}</td></tr></table>`;
  } else b = `<h2>Bảng 7, giải ${n} đội, F (%)</h2><table><tr><th>Thể thức</th><th>Số trận</th><th>K1, chênh đều</th><th>K2, một đội vượt trội</th><th>K3, ngang tài</th></tr>${THE.map(tt => { const d = DL.bang7[`${n}|${tt}`]; return `<tr${c && c.tt === tt ? ' class="chon-in"' : ''}><td>${TEN[tt]}</td><td>${d.M}</td><td>${d.K1}</td><td>${d.K2}</td><td>${d.K3}</td></tr>`; }).join('')}</table>`;
  $('#phieu').innerHTML = gan(`<h1>Phiếu tra cứu thể thức thi đấu</h1><p class="d">Theo Bảng 7 và quy tắc 4 bước, dự án DA01, Trường THPT Tứ Kiệt</p><h2>Điều kiện của giải</h2><p>Số đội: <b>${n}</b>. Số trận tối đa: <b>${q}</b>.${S.khac ? '' : ` Thực lực các đội: <b>${kb === '?' ? 'chưa rõ' : KB[kb].toLowerCase()}</b>.`}</p><h2>Kết quả tra cứu</h2>${k}${b}<p class="n">Số liệu đóng băng ngày 05/12/2026, trong phạm vi mô hình Bradley–Terry và ba kịch bản đã khảo sát. Phiếu này để tham khảo, quyết định thuộc về Ban tổ chức. In ngày ${nay}. ${DIA_CHI}</p><div class="ky-in"><div>Người lập phiếu</div><div>Ban tổ chức</div></div>`);
}
addEventListener('beforeprint', vePhieu);

/* ===== 13. ÂM BẤM (mặc định tắt) ===== */
let am = nho.doc('da01_am') === 'bat', loa = null;
function keu() { if (!am) return; try { loa = loa || new (window.AudioContext || window.webkitAudioContext)(); const t = loa.currentTime, o = loa.createOscillator(), g = loa.createGain(); o.frequency.setValueAtTime(620, t); o.frequency.exponentialRampToValueAtTime(840, t + .05); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(.06, t + .008); g.gain.exponentialRampToValueAtTime(.0001, t + .06); o.connect(g).connect(loa.destination); o.start(t); o.stop(t + .07); } catch (e) {} }

/* ===== 14. NỐI THAO TÁC ===== */
function datMau(m) { document.documentElement.dataset.mau = m; $('meta[name="theme-color"]').content = m === 'toi' ? '#0A1426' : '#12346B'; $$('.bt-mau').forEach(u => u.setAttribute('href', m === 'toi' ? '#i-sang' : '#i-toi')); $('.ch-mau').textContent = m === 'toi' ? 'tối' : 'sáng'; }
function datAm() { $('#bt-am').setAttribute('href', am ? '#i-loa' : '#i-loa-tat'); $('#ch-am').textContent = am ? 'bật' : 'tắt'; }
const VE_MUC = { 'tra-cuu': () => { veChon.khoa = ''; veChon(); }, 'bang-7': veMucBang7, 'nghien-cuu': () => { vuaCao($('#hinh-gt2'), veGT2); vuaCao($('#hinh3'), veHinh3); }, 'kiem-chung': veMucKiemChung };
function doiMuc(id, cuon = true) { if (!VE_MUC[id]) return; $$('main > section').forEach(s => s.hidden = s.id !== id); $$('.chuyen button').forEach(b => b.dataset.muc === id ? b.setAttribute('aria-current', 'page') : b.removeAttribute('aria-current')); if (id === 'bang-7' && !S.khac && KB[S.kb]) kb5 = S.kb; VE_MUC[id](); if (cuon) scrollTo(0, 0); xemThanh(); }
const kep = (x, a, b) => Math.min(b, Math.max(a, x));
function datQuy(q) { if (S.che === 'ngay') { if (q === VO_HAN) S.che = 'tran'; else { S.ngay = kep(Math.round(q / S.nhip), 1, Math.floor(999 / S.nhip)); q = S.ngay * S.nhip; } } S.quy = q === VO_HAN ? q : kep(q, 1, 999); ve(); }
function datDoi(n) { S.n = kep(n, 2, 64); ve(); }
function datChe(c) { S.che = c; if (c === 'ngay') { S.ngay = S.quy === VO_HAN ? 8 : kep(Math.round(S.quy / S.nhip), 1, 99); S.quy = kep(S.ngay * S.nhip, 1, 999); } ve(); }
const DEM = { doi: x => datDoi(S.n + x), quy: x => datQuy((S.quy === VO_HAN ? 500 : S.quy) + x), ngay: x => { S.ngay = kep(S.ngay + x, 1, Math.floor(999 / S.nhip)); S.quy = S.ngay * S.nhip; ve(); }, nhip: x => { S.nhip = kep(S.nhip + x, 1, 20); S.ngay = Math.min(S.ngay, Math.floor(999 / S.nhip)); S.quy = S.ngay * S.nhip; ve(); } };
const VIEC = {
  mau() { const m = document.documentElement.dataset.mau === 'toi' ? 'sang' : 'toi'; datMau(m); nho.ghi('da01_mau', m); },
  am() { am = !am; nho.ghi('da01_am', am ? 'bat' : 'tat'); datAm(); keu(); }, gui, in() { vePhieu(); print(); if (/Zalo/i.test(navigator.userAgent)) bao('Nếu không thấy hộp in, hãy mở trang bằng Chrome hoặc Safari'); },
  lai() { Object.assign(S, MAC_DINH); $$('dialog[open]').forEach(d => d.close()); doiMuc('tra-cuu'); ve(); }
};
document.addEventListener('click', e => {
  const b = e.target.closest('button, a, [role="button"]'); if (!b) return; const d = b.dataset; if (b.tagName !== 'A') keu();
  if ('dong' in d) b.closest('dialog').close(); else if (d.muc) doiMuc(d.muc); else if (d.hop) moHop(d.hop); else if (d.viec) VIEC[d.viec](); else if (d.goc) moGoc(d.goc); else if (d.kc) moKC(d.kc); else if (d.vd) { const [n, q, k] = d.vd.split(','); nhan(n, q, k); ve(); }
  else if (d.quy) datQuy(+d.quy); else if (d.moc) { S.khac = false; datDoi(+d.moc); } else if (d.kb) { S.kb = d.kb; ve(); } else if (d.che) datChe(d.che); else if (d.tran) { [$('#s1').value, $('#s2').value] = d.tran.split(','); veTran(); }
  else if (d.do) { // chạm vào bản đồ: lấy đúng quỹ trận tại chỗ chạm
    const [n, k, chung] = d.do.split('|'), h = b.getBoundingClientRect(), x = e.detail ? kep((e.clientX - h.left) / h.width, 0, 1) : .5; Object.assign(S, { n: +n, khac: false, kb: k, che: 'tran' }); const [a, z] = chung ? M_CHUNG : mienThuoc(); S.quy = x > .985 ? VO_HAN : kep(Math.round(a * Math.pow(z / a, x)), 1, 999); if (chung) { ve(); doiMuc('tra-cuu'); } else ve(); }
  else if (d.k) { if (b.closest('#loc3')) { kb3 = d.k; VE_MUC['nghien-cuu'](); } else { kb5 = d.k; veRung(); vuaCao($('#hinh5'), veHinh5); } }
});
document.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches('g[role="button"]')) { e.preventDefault(); const d = e.target.dataset; d.goc ? moGoc(d.goc) : moKC(d.kc); } });
$$('dialog').forEach(d => d.addEventListener('click', e => { if (e.target === d) d.close(); }));
$('#doi').addEventListener('change', e => { keu(); if (e.target.value === 'khac') { S.khac = true; S.n = CO.includes(S.n) ? 24 : S.n; } else { S.khac = false; S.n = +e.target.value; } ve(); });
$('#luc').addEventListener('change', e => { keu(); S.kb = e.target.value; ve(); });
$('#so-doi').addEventListener('input', e => { rongO(e.target); const v = nguyen(e.target.value, 2, 64); $('#loi-doi').textContent = v === null ? 'Nhập số nguyên từ 2 đến 64.' : CO.includes(v) ? `Giải ${v} đội có sẵn trong Bảng 7, bấm nút ${v} ở trên để xem số F.` : ''; if (v === null) return veLoi('Số đội phải từ 2 đến 64'); S.n = v; veKetQua(); veChon(); });
$('#quy').addEventListener('input', e => { rongO(e.target); const v = nguyen(e.target.value, 1, 999); $('#loi-quy').textContent = v === null ? 'Nhập số nguyên từ 1 đến 999.' : ''; if (v === null) return veLoi('Số trận phải từ 1 đến 999'); S.quy = v; ve(); });
for (const id of ['#quy', '#so-doi']) { $(id).addEventListener('blur', () => { veChon(); veKetQua(); }); $(id).addEventListener('focus', e => setTimeout(() => e.target.select(), 0)); $(id).addEventListener('keydown', e => { if (e.key === 'Enter') e.target.blur(); }); }
$('#vo-han').addEventListener('click', () => datQuy(S.quy === VO_HAN ? 20 : VO_HAN));
$('#truot').addEventListener('input', e => { const q = quyTu(e.target.value / 1000); if (q !== S.quy) datQuy(q); });
$('#truot').addEventListener('change', () => veChon());
$('#truot').addEventListener('keydown', e => { const b = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1, PageUp: 10, PageDown: -10 }[e.key]; if (b) { e.preventDefault(); datQuy((S.quy === VO_HAN ? 600 : S.quy) + b * (S.che === 'ngay' ? S.nhip : 1)); } });
$$('[data-dem]').forEach(b => { const [loai, x] = b.dataset.dem.split(','); let h1, h2; const lam = () => DEM[loai](+x), thoi = () => { clearTimeout(h1); clearInterval(h2); }; b.addEventListener('click', () => { if (!b.giu) lam(); b.giu = false; }); b.addEventListener('pointerdown', () => { b.giu = false; h1 = setTimeout(() => { b.giu = true; h2 = setInterval(lam, 70); }, 420); }); for (const s of ['pointerup', 'pointerleave', 'pointercancel']) b.addEventListener(s, thoi); b.addEventListener('contextmenu', e => e.preventDefault()); });
$('#s1').addEventListener('input', veTran); $('#s2').addEventListener('input', veTran); $('#nut-kt').addEventListener('click', kiemTra);

/* Thanh kết quả trên điện thoại: hiện khi ô kết quả chưa nằm trong màn hình */
function xemThanh() { const b = $('#thanh-kq'), r = $('#kq-chinh').getBoundingClientRect(), an = $('#tra-cuu').hidden || r.top < innerHeight - 200; b.classList.toggle('lan-di', an); b.setAttribute('aria-hidden', an); b.tabIndex = an ? -1 : 0; }
addEventListener('scroll', xemThanh, { passive: true });
$('#thanh-kq').addEventListener('click', () => scrollTo({ top: $('#kq-chinh').getBoundingClientRect().top + scrollY - 8, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }));
let hR, rongCu = innerWidth; addEventListener('resize', () => { clearTimeout(hR); hR = setTimeout(() => { if (innerWidth !== rongCu) { rongCu = innerWidth; const m = $$('main > section').find(s => !s.hidden); VE_MUC[m.id](); } xemThanh(); }, 120); });

/* Đưa lên màn hình chính */
let moiCai = null; addEventListener('beforeinstallprompt', e => { e.preventDefault(); moiCai = e; });
$('#cai').addEventListener('click', async () => { if (moiCai) { moiCai.prompt(); await moiCai.userChoice; moiCai = null; return; } const c = $('#cach-cai'); c.hidden = false; c.textContent = matchMedia('(display-mode: standalone)').matches ? 'Trang đã nằm trên màn hình chính của máy này.' : /iPhone|iPad/.test(navigator.userAgent) ? 'Mở trang bằng Safari, bấm nút Chia sẻ, chọn Thêm vào MH chính.' : 'Mở trang bằng Chrome, bấm nút ba chấm, chọn Thêm vào màn hình chính. Nếu đang xem trong Zalo thì chọn mở bằng trình duyệt trước.'; });

/* ===== 15. KHỞI ĐỘNG ===== */
if (!docDiaChi()) { try { const v = JSON.parse(nho.doc('da01_chon')); if (Array.isArray(v)) nhan(...v); } catch (e) {} }
datMau(document.documentElement.dataset.mau); datAm(); veKT(); veTran(); ve(); doiMuc({ '#bang7': 'bang-7', '#nghiencuu': 'nghien-cuu', '#kiemchung': 'kiem-chung' }[location.hash] || 'tra-cuu', false);
if ('serviceWorker' in navigator && location.protocol.startsWith('http')) {
  const cu = !!navigator.serviceWorker.controller; let da = false;
  addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
  navigator.serviceWorker.addEventListener('controllerchange', () => { if (cu && !da) { da = true; bao('Đã có bản mới của trang', 'Tải lại', () => location.reload()); } });
}
