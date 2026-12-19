# -*- coding: utf-8 -*-
"""
Builder for DA01 Interactive Lookup Web App (GitHub Pages + Offline PWA).
- Inherits offline WOFF2 Be Vietnam Pro + JetBrains Mono fonts, PWA offline Service Worker,
  and light/dark theme ergonomics from khovan3d reference while cutting all game bloat.
- Compiles 100% of quantitative data programmatically from the frozen archive:
  DA01_SanPham_CHINH_THUC_20261205.zip (frozen 05/12/2026).
- Zero new simulation / zero extrapolation / zero '&' characters in Vietnamese UI.
- Visual-first mobile + desktop design: icons, interactive SVG bar/trade-off/line charts,
  6-step flowchart, artistic red-stamped proposal collage, and QR evidence hub.

To update QR links later: edit `APP_QR_LINKS` below and run `py build_app.py`.
"""

import csv
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import io
import json
import math
import os
import re
import shutil
import sys
import zipfile
from PIL import Image, ImageDraw, ImageFont
import qrcode
from qrcode.constants import ERROR_CORRECT_M


def rhalf(val: float, digits: int = 2) -> float:
    q = Decimal("1") if digits == 0 else Decimal("1." + "0" * digits)
    return float(Decimal(str(val)).quantize(q, rounding=ROUND_HALF_UP))

BASE_DIR = r"E:\SP_NCKHKT_LAN1\Anti_Baocao"
ZIP_PATH = os.path.join(BASE_DIR, "DA01_SanPham_CHINH_THUC_20261205.zip")
KHOVAN_HTML = r"C:\Users\THIS PC\.gemini\antigravity\brain\33839d5f-81f1-45f5-8712-957e1a6f4cdf\scratch\khovan3d_ref\khovan3d\index.html"
POSTER_ASSETS = os.path.join(BASE_DIR, "Poster_DA01_Anti_Output", "assets")
APP_DIR = os.path.join(BASE_DIR, "DA01_App_TraCuu_GitHub")
ICONS_DIR = os.path.join(APP_DIR, "icons")
APP_ASSETS = os.path.join(APP_DIR, "assets")

# ==============================================================================
# CẤU HÌNH NHANH LINK QR TRONG APP (CHỈ CẦN THAY LINK CHỜ RỒI CHẠY `py build_app.py`)
# ==============================================================================
# Link chính thức của App trên GitHub Pages (hiển thị QR góc phải trên khi mở ở Laptop, ẩn trên Điện thoại)
APP_SELF_QR = {
    # TODO: THAY LINK GITHUB PAGES CHÍNH THỨC CỦA APP TẠI ĐÂY KHI ĐÃ XUẤT BẢN
    "url": "https://da01-tu-kiet.placeholder/app-tra-cuu-github-pages",
    "ready": False,
}

APP_QR_LINKS = [
    {
        "id": "qr1",
        "code": "QR 1",
        "accent": "#163C7E",
        "title": "Kho dữ liệu và mã nguồn đóng băng",
        "desc": "269 tệp CSV, mã Python v1.0, danh mục SHA-256 (05/12/2026).",
        "url": "https://drive.google.com/drive/folders/1uX4nNEqTOGr3qobf8Xg0sh7rCiwdWf6E?usp=sharing",
        "ready": True,
    },
    {
        "id": "qr2",
        "code": "QR 2",
        "accent": "#0284C7",
        "title": "Sổ nhật ký nghiên cứu (90 trang)",
        "desc": "Bản quét 6 lần ký xác nhận của GVHD (đã che thông tin cá nhân).",
        # TODO: THAY LINK DRIVE SỔ NHẬT KÝ TẠI ĐÂY
        "url": "https://da01-tu-kiet.placeholder/qr2-so-nhat-ky-nghien-cuu",
        "ready": False,
    },
    {
        "id": "qr3",
        "code": "QR 3",
        "accent": "#0E7490",
        "title": "Bảng tra cứu và Văn bản đề xuất 16/12",
        "desc": "Trích Mục 4.2, Bảng 7 đầy đủ và văn bản có mộc đỏ BCH Đoàn trường.",
        # TODO: THAY LINK DRIVE BẢNG TRA CỨU VÀ VĂN BẢN ĐỀ XUẤT TẠI ĐÂY
        "url": "https://da01-tu-kiet.placeholder/qr3-bang-tra-cuu-de-xuat-btc",
        "ready": False,
    },
]


def extract_offline_fonts_css() -> str:
    """Inherit Be Vietnam Pro (400-800) and JetBrains Mono (600) offline WOFF2 fonts from khovan3d."""
    with open(KHOVAN_HTML, "r", encoding="utf-8") as f:
        txt = f.read()
    blocks = re.findall(r"@font-face\s*\{[^}]+\}", txt)
    kept = []
    for b in blocks:
        fm = re.search(r"font-family:\s*'([^']+)'", b)
        if fm and fm.group(1) in ("Be Vietnam Pro", "JetBrains Mono"):
            kept.append(b)
    return "\n".join(kept)


def make_inline_qr_svg(url: str) -> str:
    qr = qrcode.QRCode(version=None, error_correction=ERROR_CORRECT_M, box_size=8, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    m = qr.get_matrix()
    n = len(m)
    rects = "".join(f"M{c},{r}h1v1h-1z" for r, row in enumerate(m) for c, v in enumerate(row) if v)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" shape-rendering="crispEdges">'
        f'<rect width="{n}" height="{n}" fill="#FFFFFF"/>'
        f'<path d="{rects}" fill="#000000"/>'
        f"</svg>"
    )


def build_pwa_icons():
    """Generate clean DA01 Sapphire-Teal-Gold PWA app icons (192, 512, apple-touch 180)."""
    os.makedirs(ICONS_DIR, exist_ok=True)
    S = 512
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Gradient-like rich rounded background (#143A7B -> #0E7490)
    for y in range(S):
        t = y / (S - 1)
        r = int(20 * (1 - t) + 14 * t)
        g = int(58 * (1 - t) + 116 * t)
        b = int(123 * (1 - t) + 144 * t)
        d.line([(0, y), (S, y)], fill=(r, g, b, 255))
    # Rounded mask
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=108, fill=255)
    im.putalpha(mask)

    # Draw 3 crisp ascending bars (LTT ice-blue, BLT amber-gold, VT bright cyan-white)
    bars = [
        (106, 278, 178, 412, (125, 211, 252, 255)),
        (216, 212, 288, 412, (251, 191, 36, 255)),
        (326, 134, 398, 412, (255, 255, 255, 255)),
    ]
    for x0, y0, x1, y1, col in bars:
        d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=col)
    # Golden star/crown dot over tallest bar
    d.ellipse([340, 80, 384, 124], fill=(253, 224, 71, 255))
    # Baseline
    d.rounded_rectangle([84, 418, 428, 434], radius=8, fill=(186, 230, 253, 220))

    im.save(os.path.join(ICONS_DIR, "icon-512.png"), "PNG")
    im.resize((192, 192), Image.Resampling.LANCZOS).save(os.path.join(ICONS_DIR, "icon-192.png"), "PNG")
    im.resize((180, 180), Image.Resampling.LANCZOS).save(os.path.join(ICONS_DIR, "apple-touch-icon.png"), "PNG")


def compile_frozen_dataset() -> dict:
    """Read 100% of numbers verbatim from DA01_SanPham_CHINH_THUC_20261205.zip."""
    with zipfile.ZipFile(ZIP_PATH, "r") as z:
        def read_csv(name):
            return list(csv.DictReader(io.StringIO(z.read(name).decode("utf-8-sig"))))

        tonghop = read_csv("05_PhanTich/TongHop_36o_KetLuan.csv")
        chinhxac = read_csv("05_PhanTich/BangVIa_ChinhXac.csv")
        gt1 = read_csv("05_PhanTich/GT1.csv")
        gt2 = read_csv("05_PhanTich/GT2.csv")
        gt3 = read_csv("05_PhanTich/GT3.csv")
        gt4 = read_csv("05_PhanTich/GT4.csv")
        tn1 = read_csv("05_PhanTich/TN1.csv")
        tn2 = read_csv("05_PhanTich/TN2.csv")
        ketluan = read_csv("05_PhanTich/BangIVb_KetLuan.csv")

        sha_raw = z.read("06_NhatKy/DanhMuc_SHA256_20261205.csv")
        sha_hex = hashlib.sha256(sha_raw).hexdigest()
        sha_rows = list(csv.DictReader(io.StringIO(sha_raw.decode("utf-8-sig"))))
        total_bytes = sum(int(r["kich_thuoc_byte"]) for r in sha_rows)

    # 1. Exact 4-team analytic values (no random error)
    exact4 = {}
    for r in chinhxac:
        k = r["kich_ban"].strip()
        exact4[k] = {
            "LTT": float(r["LTT (%)"].replace(",", ".")),
            "VT": float(r["VT_L1 (%)"].replace(",", ".")),
            "VT_L2": float(r["VT_L2 (%)"].replace(",", ".")),
            "VT_L3": float(r["VT_L3 (%)"].replace(",", ".")),
            "BLT": float(r["BLT (%)"].replace(",", ".")),
        }

    # 2. All 36 cells indexed by n -> K -> fmt
    cells = {}
    for r in tonghop:
        n = int(r["n"])
        kb = r["kich_ban"].strip()
        fmt = r["the_thuc"].strip()
        f_pct = rhalf(float(r["f"]) * 100.0, 2)
        lo_pct = rhalf(float(r["KTC_duoi"]) * 100.0, 2)
        hi_pct = rhalf(float(r["KTC_tren"]) * 100.0, 2)
        h_pct = rhalf((float(r["KTC_tren"]) - float(r["KTC_duoi"])) * 50.0, 2)
        cells.setdefault(str(n), {}).setdefault(kb, {})[fmt] = {
            "k": int(r["k"]),
            "M": int(r["M"]),
            "N": int(r["N"]),
            "source": r["nguon"].strip(),
            "f": exact4[kb][fmt] if n == 4 else f_pct,
            "f_sim": f_pct,
            "h": 0.0 if n == 4 else h_pct,
            "lo": exact4[kb][fmt] if n == 4 else lo_pct,
            "hi": exact4[kb][fmt] if n == 4 else hi_pct,
            "exact": (n == 4),
            "Fc": rhalf(float(r["Fc"]), 3),
            "Rtb": rhalf(float(r["Rtb"]), 2),
            "tau": rhalf(float(r["tau"]) * 100.0, 1),
        }

    # 3. Official GT1 pairwise signs (8, 16, 32 teams) verbatim from GT1.csv
    gt1_pairs = {}
    for r in gt1:
        # e.g. "K1 · 8 đội: F_VT > F_BLT"
        m = re.match(r"(K\d)\s*·\s*(\d+)\s*đội:\s*F_(\w+)\s*>\s*F_(\w+)", r["phep_so"].strip())
        if m:
            kb, n_s, a, b = m.groups()
            gt1_pairs[f"{n_s}|{kb}|{a}>{b}"] = {
                "dh": r["d ± h"].strip(),
                "sign": r["dau"].strip(),
            }
    # Also compute exact VT vs LTT comparison directly from frozen 36 cells (f, h) for completeness
    for n_s in ["8", "16", "32"]:
        for kb in ["K1", "K2", "K3"]:
            vt = cells[n_s][kb]["VT"]
            ltt = cells[n_s][kb]["LTT"]
            d = round(vt["f"] - ltt["f"], 1)
            hd = round(math.hypot(vt["h"], ltt["h"]), 1)
            sign = "✓" if (vt["f"] - ltt["f"]) > math.hypot(vt["h"], ltt["h"]) else "?"
            gt1_pairs[f"{n_s}|{kb}|VT>LTT"] = {
                "dh": f"{d:.1f} ± {hd:.1f} điểm %".replace(".", ","),
                "sign": sign,
            }

    # 4. TN1 tie-breaking (K1)
    tn1_out = {}
    for r in tn1:
        cfg = r["cau_hinh"].strip()
        lp = r["luat_phu"].strip()
        tn1_out.setdefault(cfg, {})[lp] = {
            "f": round(float(r["f"]) * 100.0, 2),
            "h": round(float(r["h"]) * 100.0, 2),
            "tau": round(float(r["tau"]) * 100.0, 1),
            "M_tb": round(float(r["M_tb"]), 2),
            "M0": int(r["M0"]),
        }

    # 5. TN2 seeding (LTT 8 teams K1)
    tn2_out = {}
    for r in tn2:
        cb = r["cach_boc"].strip()
        tn2_out[cb] = {
            "f": round(float(r["f"]) * 100.0, 2),
            "h": round(float(r["h"]) * 100.0, 2),
            "Fc": round(float(r["Fc"]), 3),
        }

    # 6. Verdicts table (BangIVb_KetLuan.csv)
    verdicts = []
    for r in ketluan:
        verdicts.append({
            "code": r["Giả thuyết"].strip(),
            "n_tests": int(r["Số phép so"]),
            "ok": int(r["Số ✓"]),
            "q": int(r["Số ?"]),
            "no": int(r["Số ✗"]),
            "verdict": r["Kết luận"].strip(),
        })

    return {
        "meta": {
            "freeze_date": "05/12/2026",
            "file_count": len(sha_rows),
            "total_bytes": total_bytes,
            "sha256": sha_hex,
            "sha256_short": f"{sha_hex[:8]}…{sha_hex[-4:]}",
            "notebook_pages": 90,
            "gvhd_signs": 6,
            "proposal_date": "16/12/2026",
        },
        "exact4": exact4,
        "cells": cells,
        "gt1_pairs": gt1_pairs,
        "tn1": tn1_out,
        "tn2": tn2_out,
        "verdicts": verdicts,
    }


def write_pwa_files():
    manifest = {
        "name": "DA01 — Tra cứu công bằng thể thức thi đấu",
        "short_name": "DA01 Tra cứu",
        "description": "Ứng dụng tra cứu Bảng 7 theo quy tắc 4 bước từ dữ liệu đóng băng ngày 05/12/2026 của dự án KHKT DA01 Trường THPT Tứ Kiệt.",
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "orientation": "portrait-primary",
        "background_color": "#F4F9FD",
        "theme_color": "#143A7B",
        "lang": "vi",
        "icons": [
            {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }
    with open(os.path.join(APP_DIR, "manifest.webmanifest"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    # Clean Service Worker inherited from khovan3d/sw.js (removed mp3 audio caching, kept 6s network-first)
    sw_js = """/* DA01 Tra cứu thể thức thi đấu — Service Worker (kế thừa cơ chế Network-First offline từ mẫu)
   Ưu tiên tải bản mới nhất khi có mạng; mất mạng hoặc mạng chậm (> 6s) lập tức dùng bản lưu trên máy. */
const VER = 'da01-tracuu-v1.1-20261219';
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
"""
    with open(os.path.join(APP_DIR, "sw.js"), "w", encoding="utf-8") as f:
        f.write(sw_js)


def build_index_html(fonts_css: str, dataset: dict) -> str:
    data_json = json.dumps(dataset, ensure_ascii=False)
    self_qr_svg = make_inline_qr_svg(APP_SELF_QR["url"])
    self_qr_badge = (
        '<span class="hqr-tag ok">✓ Link GitHub</span>'
        if APP_SELF_QR["ready"]
        else '<span class="hqr-tag wait">Chờ link GitHub</span>'
    )
    self_qr_modal_note = (
        f'<a class="qr-open-btn" href="{APP_SELF_QR["url"]}" target="_blank" rel="noopener" style="margin-top:8px;">Mở đường dẫn GitHub ↗</a>'
        if APP_SELF_QR["ready"]
        else '<div class="qr-modal-note">Mã giữ chỗ — sẽ cập nhật link GitHub Pages chính thức trong 1 lệnh sau khi xuất bản.</div>'
    )
    qr_cards_html = []
    for item in APP_QR_LINKS:
        svg = make_inline_qr_svg(item["url"])
        status_pill = (
            '<span class="qr-status ok">Link sẵn sàng</span>'
            if item["ready"]
            else '<span class="qr-status wait">Đang cập nhật link</span>'
        )
        btn_html = (
            f'<a class="qr-open-btn" href="{item["url"]}" target="_blank" rel="noopener">Mở liên kết ↗</a>'
            if item["ready"]
            else '<span class="qr-open-btn disabled">Chờ gắn link thật</span>'
        )
        qr_cards_html.append(
            f"""
            <div class="qr-hub-card" style="--ac:{item['accent']}">
              <div class="qr-hub-bar"></div>
              <div class="qr-hub-top">
                <span class="qr-hub-pill">{item['code']}</span>
                {status_pill}
              </div>
              <div class="qr-svg-wrap">{svg}</div>
              <div class="qr-hub-title">{item['title']}</div>
              <div class="qr-hub-desc">{item['desc']}</div>
              {btn_html}
            </div>
            """
        )
    qr_hub_html = "\n".join(qr_cards_html)

    return f"""<!DOCTYPE html>
<html lang="vi" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <title>DA01 — Tra cứu thể thức thi đấu (Bảng 7 và Quy tắc 4 bước)</title>
  <meta name="description" content="Ứng dụng tra cứu thể thức thi đấu theo Bảng 7 và quy tắc 4 bước từ dữ liệu đã đóng băng ngày 05/12/2026 của dự án KHKT DA01 Trường THPT Tứ Kiệt." />
  <meta name="theme-color" content="#143A7B" />
  <meta name="mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-title" content="DA01 Tra cứu" />
  <link rel="manifest" href="manifest.webmanifest" />
  <link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png" />
  <link rel="apple-touch-icon" href="icons/apple-touch-icon.png" />
  <style>
    /* Font nhúng 100% offline kế thừa từ khovan3d: Be Vietnam Pro + JetBrains Mono (SIL OFL) */
    {fonts_css}

    :root {{
      --navy: #143A7B;
      --navy2: #184A8E;
      --blue: #0284C7;
      --teal: #0E7490;
      --sky: #7DD3FC;
      --amber: #D97706;
      --amber-bright: #F59E0B;
      --orange: #EA580C;
      --bg: #F3F8FC;
      --bg-grad: radial-gradient(90% 45% at 0% 0%, rgba(56, 189, 248, 0.14), transparent 60%), radial-gradient(80% 45% at 100% 0%, rgba(14, 116, 144, 0.12), transparent 55%), #F3F8FC;
      --card: #FFFFFF;
      --card2: #F0F7FC;
      --line: #CBE0EE;
      --text: #0F172A;
      --body: #334155;
      --muted: #64748B;
      --svg-text: #0F172A;
      --svg-body: #334155;
      --svg-muted: #64748B;
      --svg-grid: #CBD5E1;
      --svg-ci: #0F172A;
      --svg-accent: #0E7490;
      --svg-navy: #143A7B;
      --svg-orange: #C2410C;
      --shadow: 0 10px 28px -14px rgba(20, 58, 123, 0.22);
      --radius: 18px;
      --font: 'Be Vietnam Pro', system-ui, -apple-system, sans-serif;
      --mono: 'JetBrains Mono', Consolas, monospace;
    }}

    :root[data-theme="dark"] {{
      --bg: #0B1426;
      --bg-grad: radial-gradient(90% 45% at 0% 0%, rgba(2, 132, 199, 0.18), transparent 60%), #0B1426;
      --card: #12203A;
      --card2: #182A4A;
      --line: #28416C;
      --text: #F8FAFC;
      --body: #CBD5E1;
      --muted: #94A3B8;
      --svg-text: #F8FAFC;
      --svg-body: #E2E8F0;
      --svg-muted: #94A3B8;
      --svg-grid: #334E7B;
      --svg-ci: #F8FAFC;
      --svg-accent: #38BDF8;
      --svg-navy: #7DD3FC;
      --svg-orange: #FB923C;
      --shadow: 0 12px 30px -14px rgba(0, 0, 0, 0.55);
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      font-family: var(--font);
      background: var(--bg-grad);
      color: var(--text);
      min-height: 100dvh;
      line-height: 1.45;
      padding-bottom: 84px;
    }}

    /* ==================== TOP HERO BANNER (THẺ DỰ THI DNA) ==================== */
    .topbar {{
      background: linear-gradient(112deg, #143A7B 0%, #185195 52%, #0E7490 88%, #1D9BB8 100%);
      color: #FFFFFF;
      position: relative;
      overflow: hidden;
      border-bottom: 4px solid #38BDF8;
    }}
    .topbar-mesh {{
      position: absolute; inset: 0; opacity: 0.22; pointer-events: none;
    }}
    .topbar-inner {{
      position: relative; z-index: 2;
      max-width: 1120px; margin: 0 auto;
      padding: 15px 18px 15px 18px;
      display: flex; align-items: center; justify-content: space-between; gap: 18px;
    }}
    .brand {{ display: flex; align-items: center; gap: 14px; min-width: 0; flex: 1; }}
    .brand-logo {{
      width: 58px; height: 58px; border-radius: 50%; object-fit: contain; flex-shrink: 0;
      border: 2px solid rgba(255, 255, 255, 0.55);
      background: rgba(255, 255, 255, 0.14);
      filter: drop-shadow(0 4px 12px rgba(0, 0, 0, 0.30));
    }}
    .brand-txt {{ display: flex; flex-direction: column; gap: 4px; min-width: 0; }}
    .brand-kicker {{
      display: inline-flex; align-items: center; align-self: flex-start;
      font-size: 11px; font-weight: 800; color: #FDE047; letter-spacing: 0.45px;
      text-transform: uppercase; line-height: 1.25;
      background: rgba(10, 30, 68, 0.34); border: 1px solid rgba(253, 224, 71, 0.35);
      padding: 2px 9px; border-radius: 999px;
    }}
    .brand-title {{
      font-size: 19.5px; font-weight: 800; line-height: 1.24; color: #FFFFFF;
      letter-spacing: -0.15px;
    }}
    .brand-sub {{
      font-size: 12.5px; color: #CFFAFE; font-weight: 500; line-height: 1.3;
    }}
    .header-right {{
      display: flex; align-items: center; gap: 12px; flex-shrink: 0;
    }}
    /* Laptop-only App QR Card (ẩn hoàn toàn trên điện thoại < 860px) */
    .header-qr-card {{
      display: none;
      align-items: center; gap: 10px;
      padding: 6px 12px 6px 7px; border-radius: 14px;
      background: rgba(255, 255, 255, 0.13);
      border: 1.5px solid rgba(186, 230, 253, 0.44);
      color: #FFFFFF; cursor: pointer; text-align: left; font-family: var(--font);
      transition: transform 0.16s, background 0.16s, border-color 0.16s;
    }}
    .header-qr-card:hover {{
      background: rgba(255, 255, 255, 0.22);
      border-color: #FDE047;
      transform: translateY(-1px);
    }}
    @media (min-width: 860px) {{
      .header-qr-card {{ display: inline-flex; }}
    }}
    .hqr-box {{
      width: 56px; height: 56px; padding: 3px; border-radius: 9px;
      background: #FFFFFF; flex-shrink: 0;
      box-shadow: 0 3px 10px rgba(0, 0, 0, 0.22);
    }}
    .hqr-box svg {{ width: 100%; height: 100%; display: block; }}
    .hqr-txt {{ display: flex; flex-direction: column; gap: 2px; }}
    .hqr-title {{ font-size: 12px; font-weight: 800; color: #FDE047; line-height: 1.2; white-space: nowrap; }}
    .hqr-sub {{ font-size: 10.5px; font-weight: 600; color: #E0F2FE; line-height: 1.25; white-space: nowrap; }}
    .hqr-tag {{
      display: inline-block; align-self: flex-start; margin-top: 2px;
      font-size: 9.5px; font-weight: 800; padding: 1.5px 7px; border-radius: 99px;
    }}
    .hqr-tag.ok {{ background: #DCFCE7; color: #166534; }}
    .hqr-tag.wait {{ background: rgba(254, 243, 199, 0.92); color: #92400E; }}

    .top-actions {{ display: flex; align-items: center; gap: 7px; flex-shrink: 0; }}
    .icon-btn {{
      height: 40px; min-width: 40px; padding: 0 10px; border-radius: 12px;
      border: 1.5px solid rgba(186, 230, 253, 0.42);
      background: rgba(255, 255, 255, 0.14); color: #FFFFFF;
      display: inline-flex; align-items: center; justify-content: center; gap: 6px;
      font-family: var(--font); font-size: 12px; font-weight: 700;
      cursor: pointer; transition: transform 0.15s, background 0.15s, border-color 0.15s;
    }}
    .icon-btn:hover {{ background: rgba(255, 255, 255, 0.24); transform: translateY(-1px); }}
    .icon-btn.sq {{ width: 40px; padding: 0; }}
    .sound-btn.on {{ border-color: rgba(253, 224, 71, 0.72); background: rgba(253, 224, 71, 0.16); color: #FEF9C3; }}
    .sound-btn.off {{ opacity: 0.76; }}
    .sound-lbl {{ display: none; }}
    @media (min-width: 960px) {{ .sound-lbl {{ display: inline; }} }}

    /* QR Zoom Lightbox Modal (Laptop) */
    .qr-modal-bg {{
      position: fixed; inset: 0; z-index: 120;
      background: rgba(11, 20, 38, 0.68); backdrop-filter: blur(5px);
      display: none; align-items: center; justify-content: center; padding: 20px;
    }}
    .qr-modal-bg.open {{ display: flex; animation: fadeIn 0.18s ease; }}
    .qr-modal-card {{
      width: 100%; max-width: 360px; background: var(--card); color: var(--text);
      border: 2px solid var(--teal); border-radius: 22px; padding: 22px;
      text-align: center; box-shadow: 0 24px 50px rgba(0, 0, 0, 0.42);
    }}
    .qr-modal-svg {{
      width: 226px; height: 226px; margin: 12px auto; padding: 8px;
      background: #FFFFFF; border-radius: 14px; border: 2px solid #CBD5E1;
    }}
    .qr-modal-svg svg {{ width: 100%; height: 100%; display: block; }}
    .qr-modal-note {{
      font-size: 11.5px; color: var(--muted); line-height: 1.4;
      background: var(--card2); border-radius: 10px; padding: 8px 10px; margin-top: 8px;
    }}
    .qr-modal-close {{
      margin-top: 12px; width: 100%; padding: 9px 14px; border-radius: 11px;
      border: 1.5px solid var(--line); background: var(--card2); color: var(--text);
      font-family: var(--font); font-size: 13px; font-weight: 800; cursor: pointer;
    }}

    /* Integrity Lock Banner */
    .freeze-strip {{
      background: rgba(10, 30, 68, 0.48);
      border-top: 1px solid rgba(186, 230, 253, 0.22);
      padding: 6px 18px;
      font-size: 11.5px; font-weight: 600; color: #E0F2FE;
    }}
    .freeze-strip-in {{
      max-width: 1120px; margin: 0 auto;
      display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
    }}
    .freeze-pill {{
      display: block; line-height: 1.35;
    }}
    .freeze-pill strong {{ color: #FDE047; }}
    .freeze-hash {{ font-family: var(--mono); color: #7DD3FC; font-size: 11px; white-space: nowrap; }}

    /* ==================== DESKTOP TOP TABS + MOBILE BOTTOM NAV (COLORFUL SVG ICONS) ==================== */
    .nav-tabs {{
      max-width: 1120px; margin: 14px auto 0 auto; padding: 0 16px;
      display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px;
    }}
    .nav-btn {{
      border: 1.5px solid var(--line); background: var(--card); color: var(--body);
      border-radius: 15px; padding: 9px 12px;
      display: flex; align-items: center; justify-content: center; gap: 10px;
      font-family: var(--font); font-size: 13.5px; font-weight: 800;
      cursor: pointer; transition: all 0.16s; box-shadow: var(--shadow);
    }}
    .nav-btn:hover:not(.active) {{
      border-color: var(--blue); transform: translateY(-1px);
    }}
    .nav-ic-wrap {{
      width: 32px; height: 32px; border-radius: 10px; flex-shrink: 0;
      display: inline-flex; align-items: center; justify-content: center;
      background: var(--ic-bg, #E0F2FE); border: 1px solid rgba(14, 116, 144, 0.16);
      transition: transform 0.16s, background 0.16s;
    }}
    :root[data-theme="dark"] .nav-ic-wrap {{
      background: rgba(255, 255, 255, 0.11); border-color: rgba(186, 230, 253, 0.22);
    }}
    .nav-ic-wrap svg {{ width: 22px; height: 22px; display: block; }}
    .nav-btn.active {{
      background: linear-gradient(135deg, #143A7B 0%, #0E7490 100%);
      color: #FFFFFF; border-color: transparent;
      box-shadow: 0 9px 22px -8px rgba(14, 116, 144, 0.72);
    }}
    .nav-btn.active .nav-ic-wrap {{
      background: rgba(255, 255, 255, 0.95);
      border-color: rgba(255, 255, 255, 0.95);
      box-shadow: 0 2px 8px rgba(10, 30, 68, 0.22);
    }}

    @media (max-width: 720px) {{
      .topbar-inner {{ padding: 12px 14px; gap: 10px; }}
      .brand {{ gap: 10px; }}
      .brand-logo {{ width: 44px; height: 44px; }}
      .brand-kicker {{ font-size: 10px; padding: 2px 7px; border-radius: 8px; }}
      .brand-title {{ font-size: 14.5px; }}
      .brand-sub {{ font-size: 11px; }}
      .icon-btn {{ height: 36px; min-width: 36px; padding: 0 8px; border-radius: 10px; }}
      .icon-btn.sq {{ width: 36px; }}
      .nav-tabs {{
        position: fixed; bottom: 0; left: 0; right: 0; z-index: 50;
        margin: 0; padding: 7px 8px calc(7px + env(safe-area-inset-bottom));
        background: var(--card); border-top: 1.5px solid var(--line);
        box-shadow: 0 -8px 24px rgba(15, 23, 42, 0.12);
        gap: 5px;
      }}
      .nav-btn {{
        flex-direction: column; gap: 4px; padding: 6px 3px;
        font-size: 10.5px; line-height: 1.15; border: none; box-shadow: none; background: transparent;
        border-radius: 12px;
      }}
      .nav-ic-wrap {{ width: 30px; height: 30px; border-radius: 9px; }}
      .nav-ic-wrap svg {{ width: 20px; height: 20px; }}
      .nav-btn.active {{
        background: linear-gradient(135deg, #143A7B, #0E7490);
        color: #FFFFFF;
      }}
    }}

    /* ==================== MAIN CONTAINER & PANELS ==================== */
    .wrap {{ max-width: 1120px; margin: 14px auto 0 auto; padding: 0 16px; }}
    .tab-pane {{ display: none; animation: fadeIn 0.2s ease; }}
    .tab-pane.active {{ display: block; }}
    @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: none; }} }}

    .card {{
      background: var(--card);
      border: 1.5px solid var(--line);
      border-radius: var(--radius);
      padding: 16px;
      box-shadow: var(--shadow);
      margin-bottom: 14px;
    }}
    .card-accent {{ border: 2.5px solid var(--teal); }}

    .sec-head {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
      margin-bottom: 12px;
    }}
    .sec-head-l {{ display: flex; align-items: center; gap: 9px; }}
    .step-badge {{
      background: linear-gradient(135deg, #0284C7, #0E7490);
      color: #FFFFFF; font-size: 12px; font-weight: 800;
      padding: 4px 10px; border-radius: 8px; white-space: nowrap;
    }}
    .step-badge.navy {{ background: var(--navy); }}
    .step-badge.orange {{ background: var(--orange); }}
    .sec-title {{ font-size: 16px; font-weight: 800; color: var(--text); }}

    /* ==================== TAB 1: 4-STEP INTERACTIVE LOOKUP ==================== */
    .lookup-grid {{
      display: grid; grid-template-columns: 1fr; gap: 14px;
    }}
    @media (min-width: 860px) {{
      .lookup-grid {{ grid-template-columns: 1.02fr 1.15fr; align-items: start; }}
    }}

    /* Quick Preset Strip */
    .preset-strip {{
      display: flex; gap: 7px; overflow-x: auto; padding-bottom: 4px; margin-bottom: 12px;
      scrollbar-width: none;
    }}
    .preset-strip::-webkit-scrollbar {{ display: none; }}
    .preset-chip {{
      flex-shrink: 0; border: 1.5px solid var(--line); background: var(--card);
      color: var(--navy2); font-family: var(--font); font-size: 12px; font-weight: 700;
      padding: 7px 12px; border-radius: 999px; cursor: pointer;
      display: inline-flex; align-items: center; gap: 5px; transition: all 0.15s;
    }}
    :root[data-theme="dark"] .preset-chip {{ color: #7DD3FC; }}
    .preset-chip:hover, .preset-chip.hot {{
      background: #E0F2FE; border-color: #0284C7; color: #0369A1;
    }}

    /* Step 1: Team Size Segmented Pills */
    .n-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }}
    .n-btn {{
      border: 2px solid var(--line); background: var(--card2); color: var(--text);
      border-radius: 13px; padding: 10px 6px; cursor: pointer;
      font-family: var(--font); transition: all 0.15s; text-align: center;
    }}
    .n-btn .nv {{ display: block; font-size: 20px; font-weight: 800; line-height: 1.1; }}
    .n-btn .ns {{ display: block; font-size: 11px; font-weight: 600; color: var(--muted); margin-top: 2px; }}
    .n-btn.active {{
      background: linear-gradient(135deg, #143A7B, #0E7490);
      border-color: transparent; color: #FFFFFF;
      box-shadow: 0 6px 16px -6px rgba(14, 116, 144, 0.7);
    }}
    .n-btn.active .ns {{ color: #BAE6FD; }}

    /* Optional real school class count mapper */
    .real-toggle {{
      margin-top: 10px; display: flex; align-items: center; justify-content: space-between;
      gap: 8px; padding: 9px 12px; border-radius: 12px;
      background: var(--card2); border: 1px dashed var(--line);
      font-size: 12px; font-weight: 600; color: var(--body);
    }}
    .real-input-wrap {{ display: flex; align-items: center; gap: 6px; }}
    .real-input {{
      width: 66px; padding: 5px 8px; border-radius: 8px;
      border: 1.5px solid var(--blue); background: var(--card); color: var(--text);
      font-family: var(--mono); font-size: 13px; font-weight: 700; text-align: center;
    }}
    .real-note {{
      margin-top: 8px; padding: 9px 11px; border-radius: 10px;
      background: #FFFBEB; border: 1.5px solid #FCD34D; color: #92400E;
      font-size: 12px; line-height: 1.38; display: none;
    }}
    :root[data-theme="dark"] .real-note {{ background: rgba(217,119,6,0.16); color: #FDE68A; border-color: rgba(251,191,36,0.4); }}
    .real-note.show {{ display: block; }}

    /* Step 2: Budget Slider + Quick Presets */
    .budget-head {{
      display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 8px;
    }}
    .budget-val {{
      font-family: var(--mono); font-size: 22px; font-weight: 800; color: var(--teal);
    }}
    :root[data-theme="dark"] .budget-val {{ color: #38BDF8; }}
    .budget-days {{ font-size: 12px; font-weight: 600; color: var(--muted); }}
    input[type="range"].slider {{
      width: 100%; height: 8px; border-radius: 99px; outline: none;
      accent-color: #0E7490; cursor: pointer; margin: 6px 0 10px 0;
    }}
    .m-presets {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; }}
    .mp-btn {{
      border: 1.5px solid var(--line); background: var(--card2); color: var(--body);
      border-radius: 9px; padding: 7px 4px; font-family: var(--font);
      font-size: 12px; font-weight: 700; cursor: pointer; transition: all 0.14s;
    }}
    .mp-btn.active {{ background: #0284C7; color: #FFFFFF; border-color: #0284C7; }}

    /* Step 3: Visual Scenario Cards with Mini Sparkline SVG */
    .k-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }}
    .k-btn {{
      border: 2px solid var(--line); background: var(--card2); color: var(--text);
      border-radius: 14px; padding: 10px 8px; cursor: pointer;
      font-family: var(--font); text-align: center; transition: all 0.15s;
      display: flex; flex-direction: column; align-items: center; gap: 5px;
    }}
    .k-btn svg {{ width: 100%; max-width: 92px; height: 42px; display: block; }}
    .k-code {{ font-size: 13px; font-weight: 800; color: var(--navy2); }}
    :root[data-theme="dark"] .k-code {{ color: #7DD3FC; }}
    .k-lbl {{ font-size: 11px; font-weight: 600; color: var(--muted); line-height: 1.2; }}
    .k-btn.active {{
      background: #E0F2FE; border-color: #0284C7;
      box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.18);
    }}
    :root[data-theme="dark"] .k-btn.active {{ background: rgba(2, 132, 199, 0.24); border-color: #38BDF8; }}

    /* Step 4: Hero Recommendation Output Card */
    .rec-hero {{
      background: linear-gradient(145deg, #143A7B 0%, #165496 58%, #0E7490 100%);
      color: #FFFFFF; border-radius: 18px; padding: 16px;
      position: relative; overflow: hidden; margin-bottom: 12px;
    }}
    .rec-hero.warn {{ background: linear-gradient(145deg, #9A3412, #C2410C); }}
    .rec-top {{
      display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; margin-bottom: 8px;
    }}
    .rec-kicker {{
      font-size: 11.5px; font-weight: 800; color: #FDE047; letter-spacing: 0.4px; text-transform: uppercase;
    }}
    .rec-step-pills {{ display: flex; gap: 4px; flex-shrink: 0; }}
    .rsp {{
      font-size: 10.5px; font-weight: 800; padding: 2px 7px; border-radius: 99px;
      background: rgba(255,255,255,0.18); color: #ECFEFF; white-space: nowrap;
    }}
    .rec-main {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: nowrap;
    }}
    .rec-fmt {{ font-size: 24px; font-weight: 800; line-height: 1.1; color: #FFFFFF; }}
    .rec-f-box {{ text-align: right; flex-shrink: 0; }}
    .rec-f-val {{ font-family: var(--mono); font-size: 25px; font-weight: 800; color: #FDE047; line-height: 1.05; }}
    .rec-f-sub {{ font-size: 11px; color: #BAE6FD; font-weight: 600; }}
    @media (max-width: 420px) {{
      .rec-fmt {{ font-size: 21px; }}
      .rec-f-val {{ font-size: 22px; }}
    }}
    .rec-kpis {{
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 12px;
    }}
    .rk-pill {{
      background: rgba(255,255,255,0.13); border: 1px solid rgba(186,230,253,0.28);
      border-radius: 11px; padding: 8px 9px; text-align: center;
    }}
    .rk-lbl {{ font-size: 10.5px; color: #BAE6FD; font-weight: 600; }}
    .rk-val {{ font-size: 14px; font-weight: 800; color: #FFFFFF; margin-top: 2px; }}

    /* Dynamic SVG Comparison Bar Chart + Price of Fairness Chips */
    .chart-box {{
      background: var(--card2); border: 1.5px solid var(--line);
      border-radius: 14px; padding: 12px; margin-bottom: 12px;
    }}
    .chart-box svg {{ width: 100%; height: auto; display: block; }}

    .trace-list {{ display: flex; flex-direction: column; gap: 7px; }}
    .trace-item {{
      display: grid; grid-template-columns: 62px 1fr; gap: 10px; align-items: center;
      padding: 8px 10px; border-radius: 11px;
      background: var(--card2); border: 1px solid var(--line);
      font-size: 12.5px; color: var(--body);
    }}
    .trace-tag {{
      background: #0E7490; color: #FFFFFF; font-size: 11px; font-weight: 800;
      text-align: center; padding: 4px 0; border-radius: 7px;
    }}
    .trace-item strong {{ color: var(--text); }}

    .bonus-tip {{
      margin-top: 10px; padding: 10px 12px; border-radius: 12px;
      background: #FFFBEB; border: 1.5px solid #FCD34D; border-left: 5px solid #D97706;
      font-size: 12.5px; color: #78350F; line-height: 1.38;
    }}
    :root[data-theme="dark"] .bonus-tip {{ background: rgba(217,119,6,0.16); color: #FDE68A; }}

    /* ==================== TAB 2: TABLE 7 & TRADE-OFF CHART ==================== */
    .filter-row {{ display: flex; gap: 6px; flex-wrap: wrap; }}
    .flt-btn {{
      border: 1.5px solid var(--line); background: var(--card2); color: var(--body);
      padding: 6px 12px; border-radius: 99px; font-family: var(--font);
      font-size: 12px; font-weight: 700; cursor: pointer;
    }}
    .flt-btn.active {{ background: var(--navy); color: #FFFFFF; border-color: var(--navy); }}
    .tbl-scroll {{ overflow-x: auto; border-radius: 12px; border: 1.5px solid var(--line); }}
    table.t7 {{ width: 100%; border-collapse: collapse; font-size: 13px; min-width: 500px; }}
    table.t7 th {{
      background: #143A7B; color: #FFFFFF; padding: 9px 7px; font-weight: 700; text-align: center;
    }}
    table.t7 td {{
      padding: 8px 7px; border-bottom: 1px solid var(--line); text-align: center;
      color: var(--body); cursor: pointer;
    }}
    table.t7 tr.grp-start td {{ border-top: 2.5px solid #7FAAC9; }}
    table.t7 tr.best-row td:not(.col-n) {{ background: rgba(14, 116, 144, 0.10); font-weight: 700; }}
    table.t7 tr:hover td:not(.col-n) {{ background: rgba(2, 132, 199, 0.14); }}
    table.t7 tr.sel-row td:not(.col-n) {{ background: rgba(2, 132, 199, 0.22); outline: 1px solid var(--blue); }}
    table.t7 td.col-n {{ font-weight: 800; color: var(--navy2); background: var(--card2); }}
    :root[data-theme="dark"] table.t7 td.col-n {{ color: #7DD3FC; }}
    .swipe-hint {{
      display: none; font-size: 11.5px; font-weight: 700; color: var(--blue);
      text-align: right; margin-bottom: 6px;
    }}
    @media (max-width: 560px) {{ .swipe-hint.show {{ display: block; }} }}

    /* Responsive 6-Step Process Cards (Crisp on both Mobile & Desktop) */
    .proc-grid {{
      display: grid; grid-template-columns: repeat(2, 1fr); gap: 9px;
    }}
    @media (min-width: 720px) {{ .proc-grid {{ grid-template-columns: repeat(3, 1fr); gap: 11px; }} }}
    @media (min-width: 980px) {{ .proc-grid {{ grid-template-columns: repeat(6, 1fr); gap: 9px; }} }}
    .proc-step {{
      background: var(--card); border: 2px solid var(--pc); border-radius: 13px;
      padding: 11px 10px; display: flex; flex-direction: column; gap: 4px;
    }}
    .proc-top {{ display: flex; align-items: center; justify-content: space-between; }}
    .proc-badge {{
      background: var(--pc); color: #FFFFFF; font-size: 11px; font-weight: 800;
      padding: 2px 8px; border-radius: 6px;
    }}
    .proc-arr {{ font-size: 13px; font-weight: 800; color: var(--muted); }}
    .proc-title {{ font-size: 13px; font-weight: 800; color: var(--text); margin-top: 2px; }}
    .proc-sub {{ font-size: 11.5px; font-weight: 600; color: var(--muted); line-height: 1.3; }}
    .proc-kc {{
      margin-top: 10px; padding: 10px 12px; border-radius: 12px;
      background: rgba(13, 148, 136, 0.11); border: 1.5px dashed #0D9488;
      color: var(--text); font-size: 12.5px; font-weight: 700; text-align: center;
    }}
    .cell-inspector {{
      margin-top: 10px; padding: 11px 14px; border-radius: 12px;
      background: var(--card2); border: 1.5px solid var(--teal);
      display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
      font-size: 12.5px;
    }}

    /* ==================== TAB 3: PLAY-OFF, SEEDING, GT1-GT4 ==================== */
    .two-col {{ display: grid; grid-template-columns: 1fr; gap: 14px; }}
    @media (min-width: 820px) {{ .two-col {{ grid-template-columns: 1fr 1fr; }} }}

    .gt-cards-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
    @media (min-width: 720px) {{ .gt-cards-grid {{ grid-template-columns: repeat(4, 1fr); }} }}
    .gt-vcard {{
      border-radius: 14px; padding: 12px; border: 2px solid var(--line); background: var(--card2);
    }}
    .gt-vcard.ok {{ border-color: #0E7490; background: rgba(14, 116, 144, 0.08); }}
    .gt-vcard.part {{ border-color: #0284C7; background: rgba(2, 132, 199, 0.08); }}
    .gt-vcard.rej {{ border-color: #EA580C; background: rgba(234, 88, 12, 0.09); }}
    .gt-vcode {{ font-size: 19px; font-weight: 800; color: var(--navy2); }}
    .gt-vcard.rej .gt-vcode {{ color: #EA580C; }}
    .gt-vcard.ok .gt-vcode {{ color: #0E7490; }}
    .gt-vstat {{ font-size: 13px; font-weight: 800; margin: 2px 0 4px 0; }}
    .gt-vcnt {{ font-family: var(--mono); font-size: 12px; font-weight: 700; color: var(--body); }}

    .tn1-chips {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 10px; }}
    .tn1-chip {{
      border-radius: 12px; padding: 10px 8px; text-align: center;
      background: var(--card2); border: 1.5px solid var(--teal);
    }}
    .tn1-chip .t1l {{ font-size: 11.5px; font-weight: 700; color: var(--muted); }}
    .tn1-chip .t1v {{ font-family: var(--mono); font-size: 15px; font-weight: 800; color: var(--teal); }}
    .tn1-chip .t1m {{ font-size: 11px; color: var(--body); font-weight: 600; }}

    /* ==================== TAB 4: PROCESS, EVIDENCE & QR HUB ==================== */
    .qr-hub-grid {{ display: grid; grid-template-columns: 1fr; gap: 12px; }}
    @media (min-width: 720px) {{ .qr-hub-grid {{ grid-template-columns: repeat(3, 1fr); }} }}
    .qr-hub-card {{
      position: relative; overflow: hidden;
      border-radius: 16px; border: 2px solid var(--line); background: var(--card);
      padding: 18px 14px 14px 14px; display: flex; flex-direction: column; align-items: center; gap: 9px;
      text-align: center;
    }}
    .qr-hub-bar {{ position: absolute; top: 0; left: 0; right: 0; height: 7px; background: var(--ac); }}
    .qr-hub-top {{ width: 100%; display: flex; align-items: center; justify-content: space-between; }}
    .qr-hub-pill {{
      background: var(--ac); color: #FFFFFF; font-size: 11.5px; font-weight: 800;
      padding: 3px 9px; border-radius: 7px;
    }}
    .qr-status {{ font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 99px; }}
    .qr-status.ok {{ background: #DCFCE7; color: #166534; }}
    .qr-status.wait {{ background: #FEF3C7; color: #92400E; }}
    .qr-svg-wrap {{
      width: 156px; height: 156px; background: #FFFFFF; padding: 6px;
      border-radius: 12px; border: 1.5px solid #CBD5E1;
    }}
    .qr-svg-wrap svg {{ width: 100%; height: 100%; display: block; }}
    .qr-hub-title {{ font-size: 14px; font-weight: 800; color: var(--text); }}
    .qr-hub-desc {{ font-size: 12px; color: var(--muted); line-height: 1.35; }}
    .qr-open-btn {{
      margin-top: auto; width: 100%; padding: 8px 12px; border-radius: 10px;
      background: var(--ac); color: #FFFFFF; text-decoration: none;
      font-size: 12.5px; font-weight: 700; display: inline-block;
    }}
    .qr-open-btn.disabled {{ background: var(--line); color: var(--muted); cursor: default; }}

    .sha-box {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
      background: linear-gradient(95deg, #143A7B, #0E7490); color: #FFFFFF;
      border-radius: 14px; padding: 12px 14px;
    }}
    .sha-code {{
      font-family: var(--mono); font-size: 11.5px; word-break: break-all; color: #7DD3FC;
    }}
    .copy-btn {{
      border: 1.5px solid #FDE047; background: rgba(253,224,71,0.16); color: #FDE047;
      border-radius: 9px; padding: 6px 12px; font-family: var(--font);
      font-size: 12px; font-weight: 800; cursor: pointer; flex-shrink: 0;
    }}
    .ev-wrap {{
      display: grid; grid-template-columns: 1fr; gap: 14px; align-items: center;
    }}
    @media (min-width: 720px) {{ .ev-wrap {{ grid-template-columns: 0.9fr 1.1fr; }} }}
    .ev-img {{ width: 100%; max-height: 360px; object-fit: contain; display: block; }}

    .foot-note {{
      max-width: 1080px; margin: 14px auto 0 auto; padding: 0 16px;
      font-size: 11.5px; color: var(--muted); text-align: center; line-height: 1.5;
    }}
  </style>
</head>
<body>

  <!-- ==================== TOP HEADER ==================== -->
  <header class="topbar">
    <svg class="topbar-mesh" viewBox="0 0 1200 160" preserveAspectRatio="none">
      <g stroke="#BAE6FD" stroke-width="1.3" fill="none">
        <polyline points="20,25 110,65 180,20 260,85 110,65"/>
        <polyline points="960,20 1050,70 1140,30 1190,110 1050,70 1010,130"/>
      </g>
      <g fill="#E0F2FE">
        <circle cx="110" cy="65" r="3.5"/><circle cx="180" cy="20" r="3"/><circle cx="1050" cy="70" r="3.5"/><circle cx="1140" cy="30" r="3"/>
      </g>
    </svg>
    <div class="topbar-inner">
      <div class="brand">
        <img class="brand-logo" src="assets/logo_tk_circle.png" alt="Logo Trường THPT Tứ Kiệt" />
        <div class="brand-txt">
          <div class="brand-kicker">Dự án KHKT DA01 · THPT Tứ Kiệt · Đồng Tháp</div>
          <div class="brand-title">Tra cứu thể thức thi đấu (Bảng 7 và Quy tắc 4 bước)</div>
          <div class="brand-sub">HS: Trần Thế Thuận (11A1), Trần Lê Ngọc Hiếu (11A5) · GVHD: ThS. Trương Hoàng Luông</div>
        </div>
      </div>
      <div class="header-right">
        <!-- Mã QR mở nhanh App trên điện thoại (chỉ hiển thị trên Laptop >= 860px, tự ẩn trên Điện thoại) -->
        <button class="header-qr-card" id="openAppQrBtn" type="button" title="Quét bằng điện thoại để mở ứng dụng (nhấn để phóng to)">
          <div class="hqr-box">{self_qr_svg}</div>
          <div class="hqr-txt">
            <span class="hqr-title">Mở trên điện thoại</span>
            <span class="hqr-sub">Quét QR · Nhấn phóng to</span>
            {self_qr_badge}
          </div>
        </button>

        <div class="top-actions">
          <button class="icon-btn sound-btn on" id="soundBtn" type="button" title="Bật / Tắt hiệu ứng âm thanh khi chọn" aria-label="Bật tắt âm thanh" aria-pressed="true">
            <svg id="soundIcon" viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>
            <span class="sound-lbl" id="soundLbl">Âm thanh</span>
          </button>
          <button class="icon-btn sq" id="resetBtn" type="button" title="Đặt lại mặc định" aria-label="Đặt lại">
            <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/></svg>
          </button>
          <button class="icon-btn sq" id="themeBtn" type="button" title="Đổi giao diện Sáng / Tối" aria-label="Đổi màu nền">
            <svg id="themeIcon" viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
          </button>
        </div>
      </div>
    </div>
    <div class="freeze-strip">
      <div class="freeze-strip-in">
        <span class="freeze-pill">🔒 <strong>Chỉ hiển thị dữ liệu đã đóng băng ngày 05/12/2026</strong> (269 tệp · không tạo kết quả mới)</span>
        <span class="freeze-hash">SHA-256: e377bcb5…c837</span>
      </div>
    </div>
  </header>

  <!-- Lightbox Modal phóng to mã QR mở App trên điện thoại (Laptop) -->
  <div class="qr-modal-bg" id="appQrModal" role="dialog" aria-modal="true" aria-labelledby="appQrModalTitle">
    <div class="qr-modal-card">
      <div style="font-size:15px; font-weight:800; color:var(--navy2);" id="appQrModalTitle">Quét QR để mở App trên điện thoại</div>
      <div style="font-size:12px; color:var(--muted); margin-top:3px;">Dự án KHKT DA01 · Bảng 7 và Quy tắc 4 bước</div>
      <div class="qr-modal-svg">{self_qr_svg}</div>
      {self_qr_modal_note}
      <button class="qr-modal-close" id="closeAppQrBtn" type="button">Đóng</button>
    </div>
  </div>

  <!-- ==================== 4-TAB NAVIGATION (COLORFUL CUSTOM VECTOR ICONS) ==================== -->
  <nav class="nav-tabs" role="tablist" aria-label="Điều hướng chính">
    <button class="nav-btn active" data-tab="tab-lookup" role="tab" aria-selected="true">
      <span class="nav-ic-wrap" style="--ic-bg:#E0F2FE">
        <!-- Colorful 4-Step Checklist & Star Badge Icon -->
        <svg viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect x="2" y="3" width="24" height="22" rx="6" fill="#E0F2FE"/>
          <circle cx="8" cy="9" r="2.7" fill="#0284C7"/>
          <path d="M6.8 9l.85.85 1.7-1.7" stroke="#FFFFFF" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>
          <rect x="12.5" y="7.5" width="10.5" height="3" rx="1.5" fill="#143A7B"/>
          <circle cx="8" cy="15.2" r="2.7" fill="#0D9488"/>
          <path d="M6.8 15.2l.85.85 1.7-1.7" stroke="#FFFFFF" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>
          <rect x="12.5" y="13.7" width="8.2" height="3" rx="1.5" fill="#0E7490"/>
          <circle cx="8" cy="21.4" r="2.7" fill="#F59E0B"/>
          <path d="M6.8 21.4l.85.85 1.7-1.7" stroke="#FFFFFF" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>
          <rect x="12.5" y="19.9" width="6.2" height="3" rx="1.5" fill="#D97706"/>
          <path d="M22.2 15.8l.95 2.05 2.2.3-1.6 1.55.38 2.2-1.93-1.05-1.93 1.05.38-2.2-1.6-1.55 2.2-.3.95-2.05z" fill="#F59E0B" stroke="#B45309" stroke-width="0.7" stroke-linejoin="round"/>
        </svg>
      </span>
      <span>Tra cứu 4 bước</span>
    </button>
    <button class="nav-btn" data-tab="tab-table7" role="tab" aria-selected="false">
      <span class="nav-ic-wrap" style="--ic-bg:#DBEAFE">
        <!-- Colorful Table 7 Grid & Rising Trade-off Curve Icon -->
        <svg viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect x="2.5" y="3.5" width="23" height="21" rx="4.5" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="1.5"/>
          <path d="M2.5 8c0-2.5 2-4.5 4.5-4.5h14c2.5 0 4.5 2 4.5 4.5v1.8h-23V8z" fill="#1D4ED8"/>
          <circle cx="6.2" cy="6.6" r="1.1" fill="#FDE047"/>
          <circle cx="9.6" cy="6.6" r="1.1" fill="#7DD3FC"/>
          <line x1="9.5" y1="9.8" x2="9.5" y2="24" stroke="#93C5FD" stroke-width="1.4"/>
          <line x1="3.3" y1="14.8" x2="24.7" y2="14.8" stroke="#93C5FD" stroke-width="1.2"/>
          <line x1="3.3" y1="19.5" x2="24.7" y2="19.5" stroke="#93C5FD" stroke-width="1.2"/>
          <path d="M6 21.5L12.5 16.5L17.2 18.2L22.5 12" stroke="#EA580C" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
          <circle cx="6" cy="21.5" r="2" fill="#0284C7" stroke="#FFFFFF" stroke-width="0.9"/>
          <circle cx="12.5" cy="16.5" r="2" fill="#F59E0B" stroke="#FFFFFF" stroke-width="0.9"/>
          <circle cx="22.5" cy="12" r="2.4" fill="#0D9488" stroke="#FFFFFF" stroke-width="1"/>
        </svg>
      </span>
      <span>Bảng 7 và Đánh đổi</span>
    </button>
    <button class="nav-btn" data-tab="tab-insights" role="tab" aria-selected="false">
      <span class="nav-ic-wrap" style="--ic-bg:#FEF3C7">
        <!-- Colorful Play-off Bars + Championship Trophy Spark + Hypothesis Check Icon -->
        <svg viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect x="3" y="15.5" width="5.5" height="9" rx="2" fill="#38BDF8" stroke="#0284C7" stroke-width="1.2"/>
          <rect x="11.2" y="11" width="5.5" height="13.5" rx="2" fill="#FBBF24" stroke="#D97706" stroke-width="1.2"/>
          <rect x="19.4" y="6.5" width="5.5" height="18" rx="2" fill="#0E7490" stroke="#143A7B" stroke-width="1.2"/>
          <line x1="2" y1="24.8" x2="26" y2="24.8" stroke="#64748B" stroke-width="1.6" stroke-linecap="round"/>
          <circle cx="8.2" cy="7.2" r="4.6" fill="#10B981" stroke="#FFFFFF" stroke-width="1.1"/>
          <path d="M6.2 7.2l1.4 1.4 2.7-2.8" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
          <circle cx="22.1" cy="3.7" r="2.2" fill="#F59E0B"/>
        </svg>
      </span>
      <span>Play-off và GT1–GT4</span>
    </button>
    <button class="nav-btn" data-tab="tab-qr" role="tab" aria-selected="false">
      <span class="nav-ic-wrap" style="--ic-bg:#CCFBF1">
        <!-- Colorful QR Matrix + Verification Flow Node Icon -->
        <svg viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect x="3" y="3" width="9" height="9" rx="2.2" fill="#DBEAFE" stroke="#1D4ED8" stroke-width="1.8"/>
          <rect x="5.6" y="5.6" width="3.8" height="3.8" rx="0.9" fill="#1D4ED8"/>
          <rect x="16" y="3" width="9" height="9" rx="2.2" fill="#CCFBF1" stroke="#0D9488" stroke-width="1.8"/>
          <rect x="18.6" y="5.6" width="3.8" height="3.8" rx="0.9" fill="#0D9488"/>
          <rect x="3" y="16" width="9" height="9" rx="2.2" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.8"/>
          <rect x="5.6" y="18.6" width="3.8" height="3.8" rx="0.9" fill="#0284C7"/>
          <rect x="15.8" y="15.8" width="4.2" height="4.2" rx="1" fill="#F59E0B"/>
          <rect x="21.2" y="15.8" width="3.8" height="3.8" rx="0.9" fill="#0E7490"/>
          <rect x="15.8" y="21.2" width="3.8" height="3.8" rx="0.9" fill="#0284C7"/>
          <rect x="21.2" y="21.2" width="3.8" height="3.8" rx="0.9" fill="#EA580C"/>
        </svg>
      </span>
      <span>Quy trình và QR</span>
    </button>
  </nav>

  <main class="wrap">

    <!-- ==================== TAB 1: 4-STEP INTERACTIVE LOOKUP ==================== -->
    <section id="tab-lookup" class="tab-pane active">
      <!-- 1-tap School Tournament Presets -->
      <div class="preset-strip" aria-label="Tình huống mẫu hội thao">
        <button class="preset-chip hot" data-preset="8,20,K1">⚡ 8 đội · ≤20 trận · K1</button>
        <button class="preset-chip" data-preset="8,20,K3">⚖️ 8 đội · ≤20 trận · K3</button>
        <button class="preset-chip" data-preset="4,10,K1">🏆 Chung kết 4 đội</button>
        <button class="preset-chip" data-preset="16,40,K2">🏐 16 đội · ≤40 trận · K2</button>
        <button class="preset-chip" data-preset="32,500,K2">🌟 32 đội · K2 vượt trội</button>
      </div>

      <div class="lookup-grid">
        <!-- LEFT COLUMN: STEPS 1, 2, 3 INPUT CONTROLS -->
        <div>
          <!-- STEP 1 -->
          <div class="card">
            <div class="sec-head">
              <div class="sec-head-l">
                <span class="step-badge">Bước 1</span>
                <h2 class="sec-title">Số đội tham gia</h2>
              </div>
              <span style="font-size:12px; font-weight:700; color:var(--muted);">Mốc ngẫu nhiên 1/n</span>
            </div>
            <div class="n-grid" id="nGrid">
              <button class="n-btn" data-n="4"><span class="nv">4</span><span class="ns">1/4 = 25%</span></button>
              <button class="n-btn active" data-n="8"><span class="nv">8</span><span class="ns">1/8 = 12,5%</span></button>
              <button class="n-btn" data-n="16"><span class="nv">16</span><span class="ns">1/16 = 6,25%</span></button>
              <button class="n-btn" data-n="32"><span class="nv">32</span><span class="ns">1/32 = 3,13%</span></button>
            </div>
            <div class="real-toggle">
              <span>Tính số trận cho số lớp thật (ví dụ 21 nam, 24 nữ):</span>
              <div class="real-input-wrap">
                <input class="real-input" id="realClassInput" type="number" min="4" max="40" placeholder="24" />
                <span>lớp</span>
              </div>
            </div>
            <div class="real-note" id="realClassNote"></div>
          </div>

          <!-- STEP 2 -->
          <div class="card">
            <div class="sec-head">
              <div class="sec-head-l">
                <span class="step-badge">Bước 2</span>
                <h2 class="sec-title">Quỹ trận tối đa của trường</h2>
              </div>
              <span class="budget-days" id="budgetDays">≈ 7 ngày (~3 trận/ngày)</span>
            </div>
            <div class="budget-head">
              <span style="font-size:12.5px; color:var(--muted); font-weight:600;">Trần tổ chức được:</span>
              <span class="budget-val" id="budgetVal">20 trận</span>
            </div>
            <input type="range" class="slider" id="budgetSlider" min="3" max="500" value="20" step="1" />
            <div class="m-presets">
              <button class="mp-btn" data-m="10">≤ 10 trận</button>
              <button class="mp-btn active" data-m="20">≤ 20 trận</button>
              <button class="mp-btn" data-m="40">≤ 40 trận</button>
              <button class="mp-btn" data-m="500">Không giới hạn</button>
            </div>
          </div>

          <!-- STEP 3 -->
          <div class="card">
            <div class="sec-head">
              <div class="sec-head-l">
                <span class="step-badge">Bước 3</span>
                <h2 class="sec-title">Kịch bản thực lực các lớp</h2>
              </div>
            </div>
            <div class="k-grid" id="kGrid">
              <button class="k-btn active" data-k="K1">
                <svg viewBox="0 0 100 46">
                  <rect x="6" y="6" width="14" height="36" rx="3" fill="#0284C7"/>
                  <rect x="25" y="12" width="14" height="30" rx="3" fill="#38BDF8"/>
                  <rect x="44" y="18" width="14" height="24" rx="3" fill="#38BDF8"/>
                  <rect x="63" y="25" width="14" height="17" rx="3" fill="#7DD3FC"/>
                  <rect x="82" y="31" width="14" height="11" rx="3" fill="#BAE6FD"/>
                </svg>
                <span class="k-code">K1 · Chênh đều</span>
                <span class="k-lbl">s: 1,0 → 0,3</span>
              </button>
              <button class="k-btn" data-k="K2">
                <svg viewBox="0 0 100 46">
                  <rect x="6" y="2" width="14" height="40" rx="3" fill="#EA580C"/>
                  <rect x="25" y="22" width="14" height="20" rx="3" fill="#7DD3FC"/>
                  <rect x="44" y="27" width="14" height="15" rx="3" fill="#7DD3FC"/>
                  <rect x="63" y="31" width="14" height="11" rx="3" fill="#BAE6FD"/>
                  <rect x="82" y="35" width="14" height="7" rx="3" fill="#BAE6FD"/>
                </svg>
                <span class="k-code">K2 · 1 đội trội</span>
                <span class="k-lbl">s₁ = 1,8 | 0,9→0,3</span>
              </button>
              <button class="k-btn" data-k="K3">
                <svg viewBox="0 0 100 46">
                  <rect x="6" y="10" width="14" height="32" rx="3" fill="#0D9488"/>
                  <rect x="25" y="12" width="14" height="30" rx="3" fill="#2DD4BF"/>
                  <rect x="44" y="14" width="14" height="28" rx="3" fill="#2DD4BF"/>
                  <rect x="63" y="16" width="14" height="26" rx="3" fill="#5EEAD4"/>
                  <rect x="82" y="18" width="14" height="24" rx="3" fill="#5EEAD4"/>
                </svg>
                <span class="k-code">K3 · Ngang tài</span>
                <span class="k-lbl">s: 1,0 → 0,8</span>
              </button>
            </div>
          </div>
        </div>

        <!-- RIGHT COLUMN: STEP 4 INSTANT RECOMMENDATION + DYNAMIC CHART -->
        <div>
          <div class="card card-accent">
            <div class="sec-head">
              <div class="sec-head-l">
                <span class="step-badge">Bước 4</span>
                <h2 class="sec-title">Khuyến nghị thể thức tối ưu</h2>
              </div>
              <span id="recSourceBadge" style="font-size:11.5px; font-weight:700; color:var(--teal);">Bảng 7 · 05/12/2026</span>
            </div>

            <!-- Hero Output Banner -->
            <div class="rec-hero" id="recHero">
              <div class="rec-top">
                <span class="rec-kicker" id="recKicker">✓ KHUYẾN NGHỊ TỐI ƯU THEO QUY TẮC 4 BƯỚC</span>
                <div class="rec-step-pills">
                  <span class="rsp">B1 ✓</span><span class="rsp">B2 ✓</span><span class="rsp">B3 ✓</span><span class="rsp">B4 ✓</span>
                </div>
              </div>
              <div class="rec-main">
                <div>
                  <div class="rec-fmt" id="recFmtName">BLT · 15 trận</div>
                  <div style="font-size:12.5px; color:#E0F2FE; margin-top:3px;" id="recFmtFull">Chia bảng kết hợp loại trực tiếp</div>
                </div>
                <div class="rec-f-box">
                  <div class="rec-f-val" id="recFVal">25,0%</div>
                  <div class="rec-f-sub" id="recFSub">± 0,4 điểm % (KTC 95%)</div>
                </div>
              </div>
              <div class="rec-kpis">
                <div class="rk-pill"><div class="rk-lbl">Hơn ngẫu nhiên 1/n</div><div class="rk-val" id="recAboveRand">+12,5 điểm %</div></div>
                <div class="rk-pill"><div class="rk-lbl">Chỉ số chuẩn hóa F<sub>c</sub></div><div class="rk-val" id="recFc">0,143</div></div>
                <div class="rk-pill"><div class="rk-lbl">Bằng điểm (luật phụ τ)</div><div class="rk-val" id="recTau">81,3%</div></div>
              </div>
            </div>

            <!-- Interactive SVG Comparison Chart -->
            <div class="chart-box" id="lookupBarChart"></div>

            <!-- Concise 4-step Visual Decision Trace -->
            <div class="trace-list" id="decisionTrace"></div>

            <!-- Contextual Practical Tip (Play-off / Seeding from TN1 & TN2) -->
            <div class="bonus-tip" id="bonusTip"></div>
          </div>
        </div>
      </div>
    </section>

    <!-- ==================== TAB 2: COMPLETE TABLE 7 & TRADE-OFF CHART ==================== -->
    <section id="tab-table7" class="tab-pane">
      <div class="card">
        <div class="sec-head" style="flex-wrap:wrap;">
          <div class="sec-head-l">
            <span class="step-badge navy">Bảng 7</span>
            <h2 class="sec-title">Bảng tra cứu đầy đủ (4–32 đội)</h2>
          </div>
          <div class="filter-row" id="t7Filter">
            <button class="flt-btn active" data-k="ALL">Cả 3 kịch bản</button>
            <button class="flt-btn" data-k="K1">K1 · Chênh đều</button>
            <button class="flt-btn" data-k="K2">K2 · Vượt trội</button>
            <button class="flt-btn" data-k="K3">K3 · Ngang tài</button>
          </div>
        </div>
        <div class="swipe-hint show" id="t7SwipeHint">← Vuốt ngang bảng để xem đủ K1, K2, K3 →</div>
        <div class="tbl-scroll">
          <table class="t7" id="t7Table">
            <thead>
              <tr>
                <th>Đội</th><th>Thể thức</th><th>Trận M</th>
                <th class="col-k1">K1 (%)</th><th class="col-k2">K2 (%)</th><th class="col-k3">K3 (%)</th>
              </tr>
            </thead>
            <tbody id="t7Body"></tbody>
          </table>
        </div>
        <div class="cell-inspector" id="cellInspector">
          <span>👆 Chạm vào bất kỳ dòng nào trong Bảng 7 để xem chi tiết F<sub>c</sub>, hạng trung bình nhà vô địch và tỉ lệ bằng điểm τ.</span>
        </div>
      </div>

      <div class="card">
        <div class="sec-head" style="flex-wrap:wrap;">
          <div class="sec-head-l">
            <span class="step-badge">Hình 5</span>
            <h2 class="sec-title">Đánh đổi Công bằng F (%) và Số trận M (thang logarit)</h2>
          </div>
          <div class="filter-row" id="tradeFilter">
            <button class="flt-btn active" data-tk="K1">K1 · Chênh đều</button>
            <button class="flt-btn" data-tk="K2">K2 · 1 đội trội</button>
            <button class="flt-btn" data-tk="K3">K3 · Ngang tài</button>
          </div>
        </div>
        <div class="chart-box" id="tradeoffSvgBox"></div>
      </div>
    </section>

    <!-- ==================== TAB 3: PLAY-OFF (TN1), SEEDING (TN2) & GT1-GT4 ==================== -->
    <section id="tab-insights" class="tab-pane">
      <div class="card">
        <div class="sec-head">
          <div class="sec-head-l">
            <span class="step-badge navy">Bảng 5</span>
            <h2 class="sec-title">Tổng kết kiểm định 4 giả thuyết đăng ký trước (15/11/2026)</h2>
          </div>
        </div>
        <div class="gt-cards-grid" id="gtVerdictGrid"></div>
      </div>

      <div class="two-col">
        <!-- Box 7: Play-off TN1 + Seeding TN2 -->
        <div class="card">
          <div class="sec-head">
            <div class="sec-head-l">
              <span class="step-badge">Hình 4 · GT4</span>
              <h2 class="sec-title">Luật đá play-off khi bằng điểm (TN1, K1)</h2>
            </div>
          </div>
          <div class="chart-box" id="tn1SvgBox"></div>
          <div class="tn1-chips">
            <div class="tn1-chip"><div class="t1l">VT 4 đội</div><div class="t1v">+5,0 ± 1,0 ✓</div><div class="t1m">+0,55 trận/mùa</div></div>
            <div class="tn1-chip"><div class="t1l">VT 8 đội</div><div class="t1v">+2,1 ± 0,9 ✓</div><div class="t1m">+0,56 trận/mùa</div></div>
            <div class="tn1-chip"><div class="t1l">BLT 8 đội</div><div class="t1v">+1,2 ± 0,9 ✓</div><div class="t1m">+1,64 trận/mùa</div></div>
          </div>
          <div class="bonus-tip">
            <strong>Xếp hạt giống S1 (TN2, LTT 8 đội · K1):</strong> Tăng F từ <strong>23,37%</strong> lên <strong>27,28% (+3,9 ± 0,9 điểm % ✓)</strong> với <strong>0 trận phát sinh</strong>.
          </div>
        </div>

        <!-- Box 6: Counter-hypothesis GT3 -->
        <div class="card">
          <div class="sec-head">
            <div class="sec-head-l">
              <span class="step-badge orange">Hình 3 · GT3</span>
              <h2 class="sec-title">Kết quả trái dự đoán: VT · K2 tăng F<sub>c</sub></h2>
            </div>
          </div>
          <div class="chart-box" id="gt3SvgBox"></div>
          <div class="trace-list">
            <div class="trace-item"><span class="trace-tag" style="background:#EA580C;">Ngược</span><span>Ở VT có đội vượt trội (K2), <strong>F<sub>c</sub> tăng 0,403 → 0,630</strong> khi tăng từ 4 lên 32 đội.</span></div>
            <div class="trace-item"><span class="trace-tag">Cơ chế</span><span>Đội mạnh nhất đá <strong>31 trận</strong> thay vì 3 trận (như đề 31 câu so với 3 câu) nên giảm nhiễu sảy chân.</span></div>
            <div class="trace-item"><span class="trace-tag" style="background:#EA580C;">Trung thực</span><span>Giữ nguyên giả thuyết gốc đã đăng ký và ghi nhận <strong>GT3 bị bác bỏ (5/33 phép ✗)</strong>.</span></div>
          </div>
        </div>
      </div>
    </section>

    <!-- ==================== TAB 4: PROCESS, EVIDENCE & QR HUB ==================== -->
    <section id="tab-qr" class="tab-pane">
      <!-- QR Evidence Hub -->
      <div class="card">
        <div class="sec-head">
          <div class="sec-head-l">
            <span class="step-badge">Trung tâm QR</span>
            <h2 class="sec-title">Quét hoặc mở trực tiếp hồ sơ minh chứng chi tiết</h2>
          </div>
        </div>
        <div class="qr-hub-grid">{qr_hub_html}</div>
      </div>

      <!-- Data Freeze Integrity & Red-Stamp Proposal Evidence -->
      <div class="card">
        <div class="sec-head">
          <div class="sec-head-l">
            <span class="step-badge navy">Minh chứng</span>
            <h2 class="sec-title">Văn bản đề xuất có mộc đỏ (16/12/2026) và khóa SHA-256</h2>
          </div>
        </div>
        <div class="ev-wrap">
          <img class="ev-img" src="assets/minh_chung_de_xuat_16_12.png" alt="Minh chứng văn bản đề xuất gửi BCH Đoàn trường có mộc đỏ 16/12/2026" />
          <div style="display:flex; flex-direction:column; gap:10px;">
            <div class="trace-item"><span class="trace-tag">Đã duyệt</span><span><strong>16/12/2026:</strong> Bí thư BCH Đoàn trường THPT Tứ Kiệt ký đóng dấu đỏ tiếp thu đề xuất áp dụng cho hội thao năm học sau.</span></div>
            <div class="trace-item"><span class="trace-tag">Kiểm chứng</span><span><strong>9/9 phép KC1–KC9 đạt:</strong> tính tay Toán 11 (KC3) = <strong>0,4207</strong> khớp máy <strong>0,4208</strong>; 0 mùa sai trên 5 550 000 mùa; 35/36 ô ổn định qua 5 seed.</span></div>
            <div class="trace-item"><span class="trace-tag">Đóng băng</span><span><strong>05/12/2026:</strong> Khóa trọn bộ <strong>269 tệp</strong> (<strong>88 981 423 byte</strong>); Sổ nhật ký 90 trang (GVHD ký 6 lần).</span></div>
            <div class="sha-box">
              <div>
                <div style="font-size:11px; font-weight:700; color:#BAE6FD; margin-bottom:2px;">MÃ BĂM SHA-256 DANH MỤC ĐÓNG BĂNG (05/12/2026)</div>
                <div class="sha-code" id="shaText">e377bcb5c680cf63913ba50233cf6e1bdac9758d9635e7b7886f71d02cc8c837</div>
              </div>
              <button class="copy-btn" id="copyShaBtn">Sao chép SHA-256</button>
            </div>
          </div>
        </div>
      </div>

      <!-- Compact 6-Step Flowchart Card -->
      <div class="card">
        <div class="sec-head">
          <div class="sec-head-l">
            <span class="step-badge">Hình 1</span>
            <h2 class="sec-title">Quy trình máy tính mô phỏng và đóng băng dữ liệu</h2>
          </div>
        </div>
        <div class="chart-box" id="processMiniSvgBox"></div>
      </div>
    </section>

  </main>

  <footer class="foot-note">
    <strong>Phạm vi và liêm chính:</strong> Ứng dụng tĩnh hiển thị 100% số liệu đã đóng băng ngày <strong>05/12/2026</strong> (không chạy mô phỏng mới, không tạo kết quả nghiên cứu mới). Dấu <strong>±</strong> là nửa độ rộng KTC 95%. Tài liệu chính: Bradley và Terry (1952); Glenn (1960); McGarry và Schutz (1997); Ryvkin và Ortmann (2008); Sziklai và cs. (2022); SGK Toán 11 KNTT (2023).<br/>
    <strong>Công cụ số, AI (khớp Phiếu 06):</strong> Python 3.13.18, Colab, Sheets/Excel (mô phỏng, kiểm chứng chéo 0 sai lệch); Claude và Antigravity/Gemini hỗ trợ biên tập và xây dựng giao diện hiển thị dữ liệu đóng băng 05/12/2026.
  </footer>

<script>
// 100% DỮ LIỆU ĐÓNG BĂNG NGÀY 05/12/2026 (BẤT BIẾN - KHÔNG CHẠY MÔ PHỎNG MỚI)
const DA01 = Object.freeze({data_json});

const FMT_META = {{
  LTT: {{ name: 'Loại trực tiếp', short: 'LTT', color: '#38BDF8', stroke: '#0284C7', txt: '#0369A1' }},
  BLT: {{ name: 'Chia bảng kết hợp loại trực tiếp', short: 'BLT', color: '#F59E0B', stroke: '#B45309', txt: '#B45309' }},
  VT:  {{ name: 'Vòng tròn một lượt', short: 'VT', color: '#0E7490', stroke: '#155E75', txt: '#0E7490' }},
}};
const K_NAME = {{ K1: 'K1 · Chênh lệch đều', K2: 'K2 · Một đội vượt trội', K3: 'K3 · Các đội ngang tài' }};

const state = {{ n: 8, budget: 20, k: 'K1', t7Filter: 'ALL', tradeK: 'K1' }};

// ==================== WEB AUDIO TACTILE SOUND ENGINE (0 KB AUDIO FILES, ON/OFF TOGGLE) ====================
const SoundFX = (() => {{
  let ctx = null;
  let enabled = true;
  let lastTick = 0;
  try {{ enabled = localStorage.getItem('da01_sound') !== 'off'; }} catch(e) {{}}

  function ensureCtx() {{
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    if (!ctx) ctx = new AC();
    if (ctx.state === 'suspended') ctx.resume().catch(() => {{}});
    return ctx;
  }}

  function tone(freq, freqEnd, dur, type = 'sine', gain = 0.08, delay = 0) {{
    const c = ensureCtx();
    if (!c) return;
    const t0 = c.currentTime + delay;
    const osc = c.createOscillator();
    const g = c.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, t0);
    if (freqEnd && freqEnd !== freq) osc.frequency.exponentialRampToValueAtTime(freqEnd, t0 + dur);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(gain, t0 + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(g);
    g.connect(c.destination);
    osc.start(t0);
    osc.stop(t0 + dur + 0.015);
  }}

  return {{
    isOn() {{ return enabled; }},
    setOn(val, playConfirm = false) {{
      enabled = !!val;
      try {{ localStorage.setItem('da01_sound', enabled ? 'on' : 'off'); }} catch(e) {{}}
      if (enabled && playConfirm) this.play('success');
    }},
    play(kind = 'click') {{
      if (!enabled) return;
      if (kind === 'tick') {{
        const now = performance.now();
        if (now - lastTick < 48) return;
        lastTick = now;
        tone(960, 740, 0.022, 'triangle', 0.045);
        return;
      }}
      if (kind === 'tab') {{
        tone(523.25, 587.33, 0.06, 'triangle', 0.075, 0);
        tone(659.25, 783.99, 0.085, 'sine', 0.075, 0.045);
        return;
      }}
      if (kind === 'success') {{
        tone(587.33, 659.25, 0.07, 'sine', 0.08, 0);
        tone(880.0, 987.77, 0.12, 'sine', 0.085, 0.055);
        return;
      }}
      // Crisp soft click/pop
      tone(620, 840, 0.05, 'sine', 0.075, 0);
    }}
  }};
}})();

function fmtVN(v, d = 1) {{ return Number(v).toFixed(d).replace('.', ','); }}
function fmtInt(v) {{ return String(Math.round(Number(v))).replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, ' '); }}

// ==================== CORE 4-STEP REGISTERED DECISION RULE ====================
function evaluate4Steps(n, budget, kb) {{
  const row = DA01.cells[String(n)][kb];
  const order = n === 4 ? ['LTT', 'VT', 'BLT'] : ['LTT', 'BLT', 'VT'];
  const all = order.map(code => ({{ code, ...row[code], allowed: row[code].M <= budget }}));
  const allowed = all.filter(x => x.allowed);
  const blocked = all.filter(x => !x.allowed);

  if (allowed.length === 0) {{
    return {{ impossible: true, all, allowed, blocked, minNeeded: Math.min(...all.map(x => x.M)) }};
  }}

  // Find highest-F allowed format as benchmark (mốc)
  let bench = allowed[0];
  allowed.forEach(x => {{ if (x.f > bench.f) bench = x; }});

  // Compare every fewer-match allowed format against benchmark using frozen signs
  const kept = [bench];
  const comparisons = [];
  allowed.forEach(cand => {{
    if (cand.code === bench.code || cand.M >= bench.M) return;
    let sign = '✓', dhStr = '';
    if (n === 4) {{
      const diff = +(bench.f - cand.f).toFixed(2);
      if (Math.abs(diff) < 0.001) {{
        sign = '='; dhStr = '0,00 điểm % (đồng nhất thức chính xác)';
      }} else {{
        sign = '✓'; dhStr = fmtVN(diff, 2) + ' điểm % (tính chính xác)';
      }}
    }} else {{
      const key = `${{n}}|${{kb}}|${{bench.code}}>${{cand.code}}`;
      const pair = DA01.gt1_pairs[key];
      if (pair) {{
        sign = pair.sign; dhStr = pair.dh;
      }} else {{
        const diff = bench.f - cand.f;
        const hd = Math.hypot(bench.h, cand.h);
        sign = diff > hd ? '✓' : '?';
        dhStr = `${{fmtVN(diff, 1)}} ± ${{fmtVN(hd, 1)}} điểm %`;
      }}
    }}
    const keepCand = (sign === '?' || sign === '=');
    if (keepCand) kept.push(cand);
    comparisons.push({{ bench: bench.code, cand: cand.code, sign, dhStr, keepCand, extraM: bench.M - cand.M }});
  }});

  // Pick fewest-match format among kept
  kept.sort((a, b) => a.M - b.M);
  const winner = kept[0];
  return {{ impossible: false, all, allowed, blocked, bench, winner, kept, comparisons }};
}}

// ==================== RENDER TAB 1: LOOKUP RESULT + DYNAMIC SVG ====================
function renderLookup() {{
  // Sync controls
  document.querySelectorAll('#nGrid .n-btn').forEach(b => b.classList.toggle('active', +b.dataset.n === state.n));
  document.querySelectorAll('#kGrid .k-btn').forEach(b => b.classList.toggle('active', b.dataset.k === state.k));
  const slider = document.getElementById('budgetSlider');
  slider.value = state.budget;
  document.getElementById('budgetVal').textContent = state.budget >= 500 ? 'Không giới hạn' : `${{state.budget}} trận`;
  const estDays = Math.max(1, Math.ceil(state.budget / 3));
  document.getElementById('budgetDays').textContent = state.budget >= 500 ? 'Đủ mọi thể thức' : `≈ ${{estDays}} ngày (~3 trận/ngày)`;
  document.querySelectorAll('.mp-btn').forEach(b => b.classList.toggle('active', +b.dataset.m === state.budget));

  const res = evaluate4Steps(state.n, state.budget, state.k);
  const hero = document.getElementById('recHero');
  const traceEl = document.getElementById('decisionTrace');
  const tipEl = document.getElementById('bonusTip');

  if (res.impossible) {{
    hero.classList.add('warn');
    document.getElementById('recKicker').textContent = '⚠ QUỸ TRẬN QUÁ NHỎ';
    document.getElementById('recFmtName').textContent = `Cần tối thiểu ${{res.minNeeded}} trận`;
    document.getElementById('recFmtFull').textContent = `Ngay cả loại trực tiếp cho ${{state.n}} đội cũng cần ${{state.n - 1}} trận.`;
    document.getElementById('recFVal').textContent = '—';
    document.getElementById('recFSub').textContent = 'Tăng quỹ trận ở Bước 2';
    document.getElementById('recAboveRand').textContent = '—';
    document.getElementById('recFc').textContent = '—';
    document.getElementById('recTau').textContent = '—';
    document.getElementById('lookupBarChart').innerHTML = '';
    traceEl.innerHTML = `<div class="trace-item"><span class="trace-tag" style="background:#C2410C;">Bước 2</span><span>Cả 3 thể thức đều vượt trần <strong>${{state.budget}} trận</strong>. Hãy tăng quỹ trận lên ít nhất <strong>${{res.minNeeded}} trận</strong>.</span></div>`;
    tipEl.innerHTML = '<strong>Gợi ý thực tế:</strong> Với quỹ sân hẹp, có thể tổ chức song song 2 sân hoặc kéo dài thêm 1–2 buổi thi đấu.';
    return;
  }}

  hero.classList.remove('warn');
  const w = res.winner;
  const randPct = 100.0 / state.n;
  const aboveRand = w.f - randPct;
  document.getElementById('recKicker').textContent = '✓ KHUYẾN NGHỊ TỐI ƯU THEO QUY TẮC 4 BƯỚC';
  document.getElementById('recFmtName').textContent = `${{w.code}} · ${{w.M}} trận`;
  document.getElementById('recFmtFull').textContent = FMT_META[w.code].name;
  document.getElementById('recFVal').textContent = `${{fmtVN(w.f, w.exact ? 2 : 1)}}%`;
  document.getElementById('recFSub').textContent = w.exact ? 'Tính toán học chính xác (0 sai số)' : `± ${{fmtVN(w.h, 1)}} điểm % (KTC 95%)`;
  document.getElementById('recAboveRand').textContent = `+${{fmtVN(aboveRand, 1)}} điểm %`;
  document.getElementById('recFc').textContent = fmtVN(w.Fc, 3);
  document.getElementById('recTau').textContent = w.tau === 0 ? '0% (không hòa)' : `${{fmtVN(w.tau, 1)}}%`;

  // Render dynamic SVG horizontal comparison bar chart
  const maxVal = Math.max(68, Math.ceil(Math.max(...res.all.map(x => x.hi)) / 10) * 10 + 6);
  const W = 520, H = 196, ml = 112, mr = 102, mt = 24, mb = 32;
  const pw = W - ml - mr;
  const xOf = v => ml + (v / maxVal) * pw;
  const xRand = xOf(randPct);

  let svg = `<svg viewBox="0 0 ${{W}} ${{H}}" xmlns="http://www.w3.org/2000/svg" style="font-family:var(--font)">
    <defs>
      <pattern id="appHatchBLT" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
        <rect width="8" height="8" fill="#FBBF24"/><line x1="0" y1="0" x2="0" y2="8" stroke="#D97706" stroke-width="3"/>
      </pattern>
      <pattern id="appBlocked" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
        <rect width="8" height="8" fill="#E2E8F0"/><line x1="0" y1="0" x2="0" y2="8" stroke="#94A3B8" stroke-width="2"/>
      </pattern>
    </defs>`;

  // Grid ticks
  const step = maxVal <= 40 ? 10 : 20;
  for (let t = 0; t <= maxVal; t += step) {{
    const xx = xOf(t);
    svg += `<line x1="${{xx.toFixed(1)}}" y1="${{mt}}" x2="${{xx.toFixed(1)}}" y2="${{H - mb}}" stroke="var(--svg-grid)" stroke-width="1" opacity="0.7"/>`;
    svg += `<text x="${{xx.toFixed(1)}}" y="${{H - 12}}" text-anchor="middle" font-size="11.5" font-weight="600" fill="var(--svg-muted)">${{t}}%</text>`;
  }}
  // 1/n random benchmark dashed line
  svg += `<line x1="${{xRand.toFixed(1)}}" y1="${{mt - 6}}" x2="${{xRand.toFixed(1)}}" y2="${{H - mb}}" stroke="var(--svg-orange)" stroke-width="2" stroke-dasharray="4,3"/>`;
  svg += `<text x="${{xRand.toFixed(1)}}" y="14" text-anchor="middle" font-size="11" font-weight="800" fill="var(--svg-orange)">Ngẫu nhiên 1/${{state.n}} (${{fmtVN(randPct, randPct < 10 ? 2 : 1)}}%)</text>`;

  res.all.forEach((item, i) => {{
    const y = mt + 10 + i * 44;
    const bh = 28;
    const isWin = item.code === w.code;
    const fill = !item.allowed ? 'url(#appBlocked)' : (item.code === 'BLT' ? 'url(#appHatchBLT)' : FMT_META[item.code].color);
    const stroke = !item.allowed ? '#94A3B8' : FMT_META[item.code].stroke;
    const bw = Math.max(4, xOf(item.f) - ml);

    svg += `<text x="6" y="${{y + 13}}" font-size="13" font-weight="800" fill="${{isWin ? 'var(--svg-accent)' : (item.allowed ? 'var(--svg-body)' : 'var(--svg-muted)')}}">${{item.code}}${{isWin ? ' ★' : ''}}</text>`;
    svg += `<text x="6" y="${{y + 27}}" font-size="10.5" font-weight="600" fill="${{item.allowed ? 'var(--svg-muted)' : '#F87171'}}">${{item.M}} trận${{!item.allowed ? ' (loại)' : ''}}</text>`;
    svg += `<rect x="${{ml}}" y="${{y}}" width="${{bw.toFixed(1)}}" height="${{bh}}" rx="6" fill="${{fill}}" stroke="${{stroke}}" stroke-width="${{isWin ? 2.5 : 1.5}}" opacity="${{item.allowed ? 1 : 0.65}}"/>`;

    // 95% CI whisker for simulated sizes
    if (!item.exact) {{
      const xlo = xOf(item.lo), xhi = xOf(item.hi), cy = y + bh / 2;
      svg += `<line x1="${{xlo.toFixed(1)}}" y1="${{cy}}" x2="${{xhi.toFixed(1)}}" y2="${{cy}}" stroke="var(--svg-ci)" stroke-width="2"/>`;
      svg += `<line x1="${{xlo.toFixed(1)}}" y1="${{cy - 5}}" x2="${{xlo.toFixed(1)}}" y2="${{cy + 5}}" stroke="var(--svg-ci)" stroke-width="2"/>`;
      svg += `<line x1="${{xhi.toFixed(1)}}" y1="${{cy - 5}}" x2="${{xhi.toFixed(1)}}" y2="${{cy + 5}}" stroke="var(--svg-ci)" stroke-width="2"/>`;
    }}
    const lblX = Math.max(xOf(item.hi), ml + bw) + 8;
    const lbl = item.exact ? `${{fmtVN(item.f, 2)}}%*` : `${{fmtVN(item.f, 1)}}%`;
    svg += `<text x="${{lblX.toFixed(1)}}" y="${{y + 19}}" font-size="13" font-weight="800" fill="${{!item.allowed ? 'var(--svg-muted)' : (isWin ? 'var(--svg-accent)' : 'var(--svg-body)')}}">${{lbl}}</text>`;
  }});
  svg += '</svg>';
  document.getElementById('lookupBarChart').innerHTML = svg;

  // Render crisp 4-step decision trace
  const blkTxt = res.blocked.length ? `Loại ${{res.blocked.map(x => `${{x.code}} (${{x.M}} trận)`).join(', ')}} vì vượt trần ${{state.budget}} trận.` : `Cả 3 thể thức đều nằm trong trần ${{state.budget}} trận.`;
  let cmpTxt = `Chỉ còn <strong>${{w.code}}</strong> thỏa quỹ trận nên chọn ngay.`;
  if (res.comparisons.length) {{
    cmpTxt = res.comparisons.map(c => {{
      const verb = c.keepCand ? `dấu <strong>${{c.sign}}</strong> → giữ ${{c.cand}} để tiết kiệm ${{c.extraM}} trận` : `dấu <strong>✓</strong> → loại ${{c.cand}} vì kém rõ`;
      return `So mốc <strong>${{c.bench}}</strong> với <strong>${{c.cand}}</strong>: chênh ${{c.dhStr}} — ${{verb}}`;
    }}).join('; ') + `.`;
  }}
  traceEl.innerHTML = `
    <div class="trace-item"><span class="trace-tag">Bước 1–2</span><span>Quy mô <strong>${{state.n}} đội</strong> · ${{blkTxt}}</span></div>
    <div class="trace-item"><span class="trace-tag">Bước 3</span><span>Kịch bản <strong>${{K_NAME[state.k]}}</strong> · Mốc F cao nhất là <strong>${{res.bench.code}} (${{fmtVN(res.bench.f, res.bench.exact ? 2 : 1)}}%)</strong>.</span></div>
    <div class="trace-item"><span class="trace-tag" style="background:#143A7B;">Bước 4</span><span>${{cmpTxt}}</span></div>
  `;

  // Contextual recommendation tip (Play-off / Seeding)
  if (state.n === 4 && w.code === 'BLT') {{
    const vtPlay = DA01.exact4[state.k].VT_L3;
    tipEl.innerHTML = `<strong>Mẹo vòng chung kết 4 đội (tính chính xác):</strong> BLT (7 trận) đạt <strong>${{fmtVN(w.f,2)}}%</strong>, vượt VT bốc thăm (6 trận: ${{fmtVN(DA01.exact4[state.k].VT,2)}}%). Nếu bổ sung <strong>play-off khi bằng điểm</strong>, VT + play-off (~6,55 trận) đạt tới <strong>${{fmtVN(vtPlay,2)}}%</strong>.`;
  }} else if (w.code === 'BLT') {{
    tipEl.innerHTML = `<strong>Khuyến nghị điều lệ (GT4 · 3/3 ✓):</strong> Khi bằng điểm ở thể thức BLT nên bổ sung <strong>play-off thay bốc thăm</strong> — ở BLT 8 đội tăng <strong>+1,2 ± 0,9 điểm %</strong>, còn ở vòng tròn 4 đội tăng tới <strong>+5,0 ± 1,0 điểm %</strong> (chỉ thêm trung bình <strong>0,55 trận/mùa</strong>).`;
  }} else if (w.code === 'VT') {{
    tipEl.innerHTML = `<strong>Khuyến nghị điều lệ (GT4 · 3/3 ✓):</strong> Khi bằng điểm ở vòng tròn, bổ sung trận <strong>đá play-off thay bốc thăm</strong> tăng <strong>+5,0 ± 1,0 điểm %</strong> (4 đội) và <strong>+2,1 ± 0,9 điểm %</strong> (8 đội), chỉ thêm khoảng <strong>0,55 trận/mùa</strong>.`;
  }} else {{
    tipEl.innerHTML = `<strong>Khuyến nghị khi bắt buộc đá LTT (TN2):</strong> Nên áp dụng <strong>xếp hạt giống S1</strong> dựa trên thành tích năm trước — ở mô hình 8 đội K1 giúp tăng <strong>+3,9 ± 0,9 điểm % (✓)</strong> với <strong>0 trận phát sinh</strong>.`;
  }}

  try {{ localStorage.setItem('da01_state', JSON.stringify(state)); }} catch(e) {{}}
}}

// ==================== TAB 2: COMPLETE TABLE 7 & LOG TRADE-OFF SVG ====================
function renderTable7() {{
  const tb = document.getElementById('t7Body');
  const fk = state.t7Filter;
  const hint = document.getElementById('t7SwipeHint');
  if (hint) hint.classList.toggle('show', fk === 'ALL');
  document.querySelectorAll('#t7Table .col-k1').forEach(el => el.style.display = (fk === 'ALL' || fk === 'K1') ? '' : 'none');
  document.querySelectorAll('#t7Table .col-k2').forEach(el => el.style.display = (fk === 'ALL' || fk === 'K2') ? '' : 'none');
  document.querySelectorAll('#t7Table .col-k3').forEach(el => el.style.display = (fk === 'ALL' || fk === 'K3') ? '' : 'none');

  let html = '';
  [4, 8, 16, 32].forEach(n => {{
    const order = n === 4 ? ['LTT', 'VT', 'BLT'] : ['LTT', 'BLT', 'VT'];
    order.forEach((fmt, idx) => {{
      const c1 = DA01.cells[n].K1[fmt], c2 = DA01.cells[n].K2[fmt], c3 = DA01.cells[n].K3[fmt];
      const isBest = (n === 4 && fmt === 'BLT') || (n > 4 && fmt === 'VT');
      const cls = (idx === 0 ? 'grp-start ' : '') + (isBest ? 'best-row' : '');
      const fStr = c => c.exact ? `${{fmtVN(c.f, 2)}}*` : `${{fmtVN(c.f, 1)}} ± ${{fmtVN(c.h, 1)}}`;
      html += `<tr class="${{cls.trim()}}" data-rn="${{n}}" data-rfmt="${{fmt}}">
        ${{idx === 0 ? `<td rowspan="3" class="col-n">${{n}}</td>` : ''}}
        <td style="font-weight:800">${{fmt}}</td>
        <td style="font-family:var(--mono); font-weight:700">${{c1.M}}</td>
        <td class="col-k1" style="${{(fk === 'ALL' || fk === 'K1') ? '' : 'display:none'}}">${{fStr(c1)}}</td>
        <td class="col-k2" style="${{(fk === 'ALL' || fk === 'K2') ? '' : 'display:none'}}">${{fStr(c2)}}</td>
        <td class="col-k3" style="${{(fk === 'ALL' || fk === 'K3') ? '' : 'display:none'}}">${{fStr(c3)}}</td>
      </tr>`;
    }});
  }});
  tb.innerHTML = html;
  tb.querySelectorAll('tr').forEach(tr => tr.addEventListener('click', () => {{
    SoundFX.play('click');
    tb.querySelectorAll('tr').forEach(x => x.classList.remove('sel-row'));
    tr.classList.add('sel-row');
    const n = tr.dataset.rn, fmt = tr.dataset.rfmt;
    const kb = fk === 'ALL' ? state.tradeK : fk;
    const c = DA01.cells[n][kb][fmt];
    document.getElementById('cellInspector').innerHTML = `
      <span><strong>${{fmt}} · ${{n}} đội (${{kb}})</strong>: M = <strong>${{c.M}} trận</strong> · F = <strong>${{fmtVN(c.f, c.exact ? 2 : 1)}}%</strong> · F<sub>c</sub> = <strong>${{fmtVN(c.Fc, 3)}}</strong> · Hạng TB r̄ = <strong>${{fmtVN(c.Rtb, 2)}}</strong> · Bằng điểm τ = <strong>${{fmtVN(c.tau, 1)}}%</strong></span>
      <span style="font-family:var(--mono); font-size:11.5px; color:var(--svg-accent); font-weight:700;">N = ${{fmtInt(c.N)}} mùa</span>`;
  }}));
}}

function renderTradeoffChart() {{
  const kb = state.tradeK;
  const W = 680, H = 296, ml = 56, mr = 36, mt = 36, mb = 44;
  const pw = W - ml - mr, ph = H - mt - mb;
  const minLog = Math.log10(2.4), maxLog = Math.log10(660);
  const yMax = kb === 'K2' ? 72 : (kb === 'K1' ? 52 : 36);
  const xPos = m => ml + ((Math.log10(m) - minLog) / (maxLog - minLog)) * pw;
  const yPos = v => mt + ph * (1 - v / yMax);

  let svg = `<svg viewBox="0 0 ${{W}} ${{H}}" xmlns="http://www.w3.org/2000/svg" style="font-family:var(--font)">`;
  // Legend
  [['LTT', '#0284C7', ''], ['BLT', '#D97706', '6,4'], ['VT', '#0E7490', '2,4']].forEach(([code, col, dash], idx) => {{
    const lx = ml + idx * 145;
    svg += `<line x1="${{lx}}" y1="15" x2="${{lx + 26}}" y2="15" stroke="${{col}}" stroke-width="3.5" stroke-dasharray="${{dash}}"/>`;
    svg += `<text x="${{lx + 32}}" y="19" font-size="12.5" font-weight="800" fill="${{col}}">${{code}}</text>`;
  }});
  // Grid Y
  for (let t = 0; t <= yMax; t += 10) {{
    const yy = yPos(t);
    svg += `<line x1="${{ml}}" y1="${{yy.toFixed(1)}}" x2="${{W - mr}}" y2="${{yy.toFixed(1)}}" stroke="var(--svg-grid)" stroke-width="1" opacity="0.65"/>`;
    svg += `<text x="${{ml - 8}}" y="${{yy + 4}}" text-anchor="end" font-size="11.5" font-weight="600" fill="var(--svg-muted)">${{t}}%</text>`;
  }}
  // Grid X (log ticks)
  [3, 7, 15, 31, 63, 120, 496].forEach(m => {{
    const xx = xPos(m);
    svg += `<line x1="${{xx.toFixed(1)}}" y1="${{mt}}" x2="${{xx.toFixed(1)}}" y2="${{H - mb}}" stroke="var(--svg-grid)" stroke-width="1" stroke-dasharray="3,3" opacity="0.55"/>`;
    svg += `<text x="${{xx.toFixed(1)}}" y="${{H - 22}}" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--svg-body)">${{m}}</text>`;
  }});
  svg += `<text x="${{ml + pw / 2}}" y="${{H - 4}}" text-anchor="middle" font-size="12" font-weight="700" fill="var(--svg-muted)">Số trận phải tổ chức M (thang logarit)</text>`;

  [['LTT', '#0284C7', ''], ['BLT', '#D97706', '7,5'], ['VT', '#0E7490', '3,4']].forEach(([fmt, col, dash]) => {{
    const pts = [4, 8, 16, 32].map(n => {{
      const c = DA01.cells[n][kb][fmt];
      return {{ n, M: c.M, f: c.f, x: xPos(c.M), y: yPos(c.f) }};
    }});
    const d = pts.map((p, i) => `${{i === 0 ? 'M' : 'L'}} ${{p.x.toFixed(1)}} ${{p.y.toFixed(1)}}`).join(' ');
    svg += `<path d="${{d}}" fill="none" stroke="${{col}}" stroke-width="3" stroke-dasharray="${{dash}}"/>`;
    pts.forEach(p => {{
      svg += `<circle cx="${{p.x.toFixed(1)}}" cy="${{p.y.toFixed(1)}}" r="5.5" fill="${{col}}" stroke="#FFFFFF" stroke-width="2"/>`;
      // Smart per-series offsets so zero labels overlap across K1, K2, K3
      let dy = -10, dx = 0, anchor = 'middle';
      if (fmt === 'LTT' && p.n > 4) {{ dy = 17; }}
      if (fmt === 'LTT' && p.n === 4) {{ dx = 4; dy = -10; }}
      if (fmt === 'VT' && p.n === 4) {{ dy = 18; dx = -6; }}
      if (fmt === 'BLT' && p.n === 4) {{ dy = -11; dx = 10; }}
      if (fmt === 'VT' && p.n === 32) {{ anchor = 'end'; dx = 6; dy = -11; }}
      svg += `<text x="${{(p.x + dx).toFixed(1)}}" y="${{(p.y + dy).toFixed(1)}}" text-anchor="${{anchor}}" font-size="11" font-weight="800" fill="${{col}}">${{p.n}}đ: ${{fmtVN(p.f, 0)}}%</text>`;
    }});
  }});
  svg += '</svg>';
  document.getElementById('tradeoffSvgBox').innerHTML = svg;
}}

// ==================== TAB 3: GT1-GT4, TN1 & GT3 CHARTS ====================
function renderInsightsTab() {{
  // 4 Verdict Cards
  const gEl = document.getElementById('gtVerdictGrid');
  gEl.innerHTML = DA01.verdicts.map(v => {{
    const cls = v.verdict.includes('bác bỏ') ? 'rej' : (v.verdict.includes('một phần') ? 'part' : 'ok');
    return `<div class="gt-vcard ${{cls}}">
      <div class="gt-vcode">${{v.code}}</div>
      <div class="gt-vstat">${{v.verdict}}</div>
      <div class="gt-vcnt">${{v.ok}} ✓ · ${{v.q}} ? · ${{v.no}} ✗</div>
    </div>`;
  }}).join('');

  // TN1 Grouped Bar Chart SVG
  const cfgs = ['VT 4 đội', 'VT 8 đội', 'BLT 8 đội'];
  const W = 480, H = 228, ml = 42, mr = 14, mt = 36, mb = 32;
  const pw = W - ml - mr, ph = H - mt - mb;
  const yP = v => mt + ph * (1 - v / 55);
  let s1 = `<svg viewBox="0 0 ${{W}} ${{H}}" xmlns="http://www.w3.org/2000/svg" style="font-family:var(--font)">
    <defs><pattern id="tn1H" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#FBBF24"/><line x1="0" y1="0" x2="0" y2="8" stroke="#D97706" stroke-width="3"/></pattern></defs>`;
  [['L1 Bốc thăm', '#7DD3FC', '#0284C7'], ['L2 Đối đầu', 'url(#tn1H)', '#B45309'], ['L3 Play-off', '#0E7490', '#155E75']].forEach(([l, fl, st], i) => {{
    const lx = ml + i * 140;
    s1 += `<rect x="${{lx}}" y="8" width="16" height="12" rx="3" fill="${{fl}}" stroke="${{st}}" stroke-width="1.5"/><text x="${{lx + 21}}" y="19" font-size="12" font-weight="700" fill="var(--svg-body)">${{l}}</text>`;
  }});
  [0, 10, 20, 30, 40, 50].forEach(t => {{
    s1 += `<line x1="${{ml}}" y1="${{yP(t).toFixed(1)}}" x2="${{W - mr}}" y2="${{yP(t).toFixed(1)}}" stroke="var(--svg-grid)" stroke-width="1" opacity="0.65"/>`;
    s1 += `<text x="${{ml - 6}}" y="${{yP(t) + 4}}" text-anchor="end" font-size="11" fill="var(--svg-muted)">${{t}}</text>`;
  }});
  cfgs.forEach((cfg, gi) => {{
    const gc = ml + (pw / 3) * (gi + 0.5);
    s1 += `<text x="${{gc.toFixed(1)}}" y="${{H - 8}}" text-anchor="middle" font-size="12.5" font-weight="800" fill="var(--svg-navy)">${{cfg}}</text>`;
    [['L1', '#7DD3FC', '#0284C7'], ['L2', 'url(#tn1H)', '#B45309'], ['L3', '#0E7490', '#155E75']].forEach(([lp, fl, st], bi) => {{
      const item = DA01.tn1[cfg][lp];
      const bw = 32, bx = gc - 52 + bi * 36, by = yP(item.f), bh = yP(0) - by;
      s1 += `<rect x="${{bx.toFixed(1)}}" y="${{by.toFixed(1)}}" width="${{bw}}" height="${{bh.toFixed(1)}}" rx="4" fill="${{fl}}" stroke="${{st}}" stroke-width="1.5"/>`;
      s1 += `<text x="${{(bx + bw/2).toFixed(1)}}" y="${{(by - 5).toFixed(1)}}" text-anchor="middle" font-size="11" font-weight="800" fill="${{lp === 'L3' ? 'var(--svg-accent)' : 'var(--svg-body)'}}">${{fmtVN(item.f, 1)}}</text>`;
    }});
  }});
  s1 += '</svg>';
  document.getElementById('tn1SvgBox').innerHTML = s1;

  // GT3 K2 Line Chart SVG (Burnt Orange VT rising 0,403 -> 0,630)
  const ns = [4, 8, 16, 32];
  const ml3 = 46, mr3 = 48, mt3 = 34, mb3 = 32, pw3 = W - ml3 - mr3, ph3 = H - mt3 - mb3;
  const x3 = i => ml3 + (pw3 * i) / 3;
  const y3 = v => mt3 + ph3 * (1 - v / 0.70);
  const vtPts = ns.map((n, i) => [x3(i), y3(DA01.cells[n].K2.VT.Fc), DA01.cells[n].K2.VT.Fc]);
  const area = `M ${{vtPts[0][0]}} ${{y3(0)}} ` + vtPts.map(p => `L ${{p[0].toFixed(1)}} ${{p[1].toFixed(1)}}`).join(' ') + ` L ${{vtPts[3][0]}} ${{y3(0)}} Z`;

  let s3 = `<svg viewBox="0 0 ${{W}} ${{H}}" xmlns="http://www.w3.org/2000/svg" style="font-family:var(--font)">
    <defs><linearGradient id="gt3A" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#FB923C" stop-opacity="0.28"/><stop offset="100%" stop-color="#FB923C" stop-opacity="0.02"/></linearGradient></defs>
    <rect x="${{ml3 + 8}}" y="4" width="236" height="24" rx="6" fill="rgba(234,88,12,0.12)" stroke="#EA580C" stroke-width="1.5"/>
    <text x="${{ml3 + 126}}" y="20" text-anchor="middle" font-size="12" font-weight="800" fill="var(--svg-orange)">▲ VT tăng ngược dự đoán (✗)</text>`;
  [0, 0.2, 0.4, 0.6].forEach(t => {{
    s3 += `<line x1="${{ml3}}" y1="${{y3(t).toFixed(1)}}" x2="${{W - mr3}}" y2="${{y3(t).toFixed(1)}}" stroke="var(--svg-grid)" stroke-width="1" opacity="0.65"/>`;
    s3 += `<text x="${{ml3 - 7}}" y="${{y3(t) + 4}}" text-anchor="end" font-size="11" fill="var(--svg-muted)">${{t === 0 ? '0' : fmtVN(t, 1)}}</text>`;
  }});
  s3 += `<path d="${{area}}" fill="url(#gt3A)"/>`;
  ns.forEach((n, i) => s3 += `<text x="${{x3(i).toFixed(1)}}" y="${{H - 8}}" text-anchor="middle" font-size="12" font-weight="700" fill="var(--svg-navy)">${{n}} đội</text>`);
  [['LTT', '#0891B2', '3,4', 2.8], ['BLT', '#3B82F6', '7,5', 3.0], ['VT', '#EA580C', '', 4.0]].forEach(([code, col, dash, sw]) => {{
    const pts = ns.map((n, i) => [x3(i), y3(DA01.cells[n].K2[code].Fc), DA01.cells[n].K2[code].Fc]);
    s3 += `<path d="${{pts.map((p,i)=>(i?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)).join(' ')}}" fill="none" stroke="${{col}}" stroke-width="${{sw}}" stroke-dasharray="${{dash}}"/>`;
    pts.forEach((p, idx) => {{
      s3 += `<circle cx="${{p[0].toFixed(1)}}" cy="${{p[1].toFixed(1)}}" r="${{code==='VT'?5:4}}" fill="${{col}}" stroke="#fff" stroke-width="1.8"/>`;
      if (code === 'VT') {{
        const dy = idx === 0 ? 18 : -10;
        const dx = idx === 0 ? 18 : (idx === 3 ? -10 : 0);
        s3 += `<text x="${{(p[0]+dx).toFixed(1)}}" y="${{(p[1]+dy).toFixed(1)}}" text-anchor="middle" font-size="11.5" font-weight="800" fill="var(--svg-orange)">${{fmtVN(p[2], 3)}}</text>`;
      }}
    }});
    s3 += `<text x="${{pts[3][0] + 8}}" y="${{pts[3][1] + (code==='LTT'?10:4)}}" font-size="12" font-weight="800" fill="${{col}}">${{code}}</text>`;
  }});
  s3 += '</svg>';
  document.getElementById('gt3SvgBox').innerHTML = s3;
}}

// ==================== TAB 4: RESPONSIVE 6-STEP PROCESS FLOW GRID ====================
function renderProcessSvg() {{
  const steps = [
    ['B1', 'Thông số', '36 ô · seed cố định', '#143A7B'],
    ['B2', 'Sức mạnh', 'Kịch bản K1, K2, K3', '#1D4ED8'],
    ['B3', 'Mô phỏng', '20 000 mùa (Python)', '#0284C7'],
    ['B4', 'Cờ sát nút ⚑', 'Chạy thêm 50 000 mùa', '#EA580C'],
    ['B5', 'Đóng băng', '269 tệp · SHA-256', '#0E7490'],
    ['B6', 'Bảng 7', 'Quy tắc 4 bước', '#0D9488'],
  ];
  const cards = steps.map(([b, t, s, c], i) => `
    <div class="proc-step" style="--pc:${{c}}">
      <div class="proc-top"><span class="proc-badge">${{b}}</span>${{i < 5 ? '<span class="proc-arr">→</span>' : '<span class="proc-arr">✓</span>'}}</div>
      <div class="proc-title">${{t}}</div>
      <div class="proc-sub">${{s}}</div>
    </div>`).join('');
  document.getElementById('processMiniSvgBox').innerHTML = `
    <div class="proc-grid">${{cards}}</div>
    <div class="proc-kc">✓ Kiểm chứng KC1–KC9 đạt 9/9 (tính tay Toán 11: 0,4207 khớp máy: 0,4208 · 0 trên 5 550 000 mùa sai)</div>`;
}}

// ==================== EVENT WIRING ====================
function init() {{
  try {{
    const saved = JSON.parse(localStorage.getItem('da01_state') || 'null');
    if (saved && [4,8,16,32].includes(saved.n) && ['K1','K2','K3'].includes(saved.k)) {{
      state.n = saved.n; state.budget = Math.max(3, Math.min(500, +saved.budget || 20)); state.k = saved.k;
    }}
    const th = localStorage.getItem('da01_theme');
    if (th === 'dark') document.documentElement.setAttribute('data-theme', 'dark');
  }} catch(e) {{}}

  // Tabs
  document.querySelectorAll('.nav-btn').forEach(btn => btn.addEventListener('click', () => {{
    SoundFX.play('tab');
    document.querySelectorAll('.nav-btn').forEach(b => {{ b.classList.remove('active'); b.setAttribute('aria-selected', 'false'); }});
    document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
    btn.classList.add('active'); btn.setAttribute('aria-selected', 'true');
    document.getElementById(btn.dataset.tab).classList.add('active');
    window.scrollTo({{ top: 0, behavior: 'smooth' }});
  }}));

  // Step 1, 2, 3 inputs (with tactile audio feedback)
  document.querySelectorAll('#nGrid .n-btn').forEach(b => b.addEventListener('click', () => {{ SoundFX.play('click'); state.n = +b.dataset.n; renderLookup(); }}));
  document.querySelectorAll('#kGrid .k-btn').forEach(b => b.addEventListener('click', () => {{ SoundFX.play('click'); state.k = b.dataset.k; renderLookup(); }}));
  document.getElementById('budgetSlider').addEventListener('input', e => {{ SoundFX.play('tick'); state.budget = +e.target.value; renderLookup(); }});
  document.querySelectorAll('.mp-btn').forEach(b => b.addEventListener('click', () => {{ SoundFX.play('click'); state.budget = +b.dataset.m; renderLookup(); }}));
  document.querySelectorAll('.preset-chip').forEach(b => b.addEventListener('click', () => {{
    SoundFX.play('success');
    const [n, m, k] = b.dataset.preset.split(',');
    state.n = +n; state.budget = +m; state.k = k;
    document.querySelectorAll('.preset-chip').forEach(x => x.classList.remove('hot'));
    b.classList.add('hot');
    renderLookup();
  }}));

  // Real school class count helper (zero extrapolation!)
  document.getElementById('realClassInput').addEventListener('input', e => {{
    const v = parseInt(e.target.value, 10);
    const note = document.getElementById('realClassNote');
    if (!v || v < 4 || v > 40) {{ note.classList.remove('show'); return; }}
    SoundFX.play('click');
    const mLtt = v - 1, mVt = (v * (v - 1)) / 2;
    const nearest = [4, 8, 16, 32].reduce((a, b) => Math.abs(b - v) < Math.abs(a - v) ? b : a);
    state.n = nearest;
    renderLookup();
    note.innerHTML = `<strong>Với ${{v}} lớp thật:</strong> LTT cần đúng <strong>${{mLtt}} trận</strong>, vòng tròn cần <strong>${{mVt}} trận</strong>. App đã chọn mốc gần nhất đã đóng băng là <strong>${{nearest}} đội</strong> để tham chiếu định hướng (không ngoại suy số liệu F ngoài 4 quy mô 4, 8, 16, 32 đội).`;
    note.classList.add('show');
  }});

  // Table 7 & Trade-off filters
  document.querySelectorAll('#t7Filter .flt-btn').forEach(b => b.addEventListener('click', () => {{
    SoundFX.play('click');
    document.querySelectorAll('#t7Filter .flt-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active'); state.t7Filter = b.dataset.k; renderTable7();
  }}));
  document.querySelectorAll('#tradeFilter .flt-btn').forEach(b => b.addEventListener('click', () => {{
    SoundFX.play('click');
    document.querySelectorAll('#tradeFilter .flt-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active'); state.tradeK = b.dataset.tk; renderTradeoffChart();
  }}));

  // Laptop App QR Zoom Modal
  const qrModal = document.getElementById('appQrModal');
  const openQrBtn = document.getElementById('openAppQrBtn');
  const closeQrBtn = document.getElementById('closeAppQrBtn');
  if (openQrBtn && qrModal) {{
    openQrBtn.addEventListener('click', () => {{ SoundFX.play('click'); qrModal.classList.add('open'); }});
    closeQrBtn?.addEventListener('click', () => {{ SoundFX.play('click'); qrModal.classList.remove('open'); }});
    qrModal.addEventListener('click', e => {{ if (e.target === qrModal) {{ SoundFX.play('click'); qrModal.classList.remove('open'); }} }});
    document.addEventListener('keydown', e => {{ if (e.key === 'Escape' && qrModal.classList.contains('open')) qrModal.classList.remove('open'); }});
  }}

  // Sound Effect On/Off Toggle
  const soundBtn = document.getElementById('soundBtn');
  const soundIcon = document.getElementById('soundIcon');
  const soundLbl = document.getElementById('soundLbl');
  const syncSoundUI = () => {{
    const on = SoundFX.isOn();
    if (!soundBtn) return;
    soundBtn.classList.toggle('on', on);
    soundBtn.classList.toggle('off', !on);
    soundBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
    soundBtn.title = on ? 'Hiệu ứng âm thanh đang BẬT (nhấn để tắt)' : 'Hiệu ứng âm thanh đang TẮT (nhấn để bật)';
    if (soundLbl) soundLbl.textContent = on ? 'Âm: Bật' : 'Âm: Tắt';
    if (soundIcon) {{
      soundIcon.innerHTML = on
        ? '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/>'
        : '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="23" y1="9" x2="17" y2="15"/><line x1="17" y1="9" x2="23" y2="15"/>';
    }}
  }};
  syncSoundUI();
  soundBtn?.addEventListener('click', () => {{
    SoundFX.setOn(!SoundFX.isOn(), true);
    syncSoundUI();
  }});

  // Reset & Theme toggle & Copy SHA
  document.getElementById('resetBtn').addEventListener('click', () => {{
    SoundFX.play('click');
    state.n = 8; state.budget = 20; state.k = 'K1';
    document.getElementById('realClassInput').value = '';
    document.getElementById('realClassNote').classList.remove('show');
    renderLookup();
  }});
  const syncThemeIcon = th => {{
    const ic = document.getElementById('themeIcon');
    if (!ic) return;
    ic.innerHTML = th === 'dark'
      ? '<circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>'
      : '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>';
  }};
  syncThemeIcon(document.documentElement.getAttribute('data-theme') || 'light');

  document.getElementById('themeBtn').addEventListener('click', () => {{
    SoundFX.play('click');
    const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    syncThemeIcon(next);
    try {{ localStorage.setItem('da01_theme', next); }} catch(e) {{}}
  }});
  document.getElementById('copyShaBtn').addEventListener('click', () => {{
    SoundFX.play('success');
    const sha = document.getElementById('shaText').textContent.trim();
    navigator.clipboard?.writeText(sha);
    const btn = document.getElementById('copyShaBtn');
    btn.textContent = '✓ Đã sao chép!';
    setTimeout(() => btn.textContent = 'Sao chép SHA-256', 1800);
  }});

  renderLookup();
  renderTable7();
  renderTradeoffChart();
  renderInsightsTab();
  renderProcessSvg();

  // Register offline Service Worker (inherited from khovan3d PWA pattern)
  if ('serviceWorker' in navigator && location.protocol.startsWith('http')) {{
    window.addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {{}}));
  }}
}}

document.addEventListener('DOMContentLoaded', init);
</script>
</body>
</html>
"""


def write_readme():
    md = """# Ứng dụng Tra cứu Thể thức Thi đấu — Dự án KHKT DA01 (Trường THPT Tứ Kiệt)

Ứng dụng web tĩnh (PWA chạy được cả khi ngoại tuyến) chuyển hóa **Bảng 7 và Quy tắc 4 bước** thành công cụ tra cứu trực quan trên điện thoại và máy tính dành cho Ban tổ chức Hội thao và Giám khảo Cuộc thi KHKT tỉnh Đồng Tháp 2026–2027.

## Nguyên tắc liêm chính khoa học
- **Không phải kết quả nghiên cứu mới:** Toàn bộ số liệu trong `index.html` được trích xuất nguyên trạng bằng mã Python từ kho sản phẩm đã đóng băng ngày **05/12/2026** (`DA01_SanPham_CHINH_THUC_20261205.zip`, `269 tệp`, `88 981 423 byte`, `SHA-256: e377bcb5c680cf63913ba50233cf6e1bdac9758d9635e7b7886f71d02cc8c837`).
- Ứng dụng không chạy mô phỏng mới, không ngoại suy giá trị F ngoài 4 quy mô đã đóng băng (`4, 8, 16, 32 đội`).

## 3 bước đưa lên GitHub Pages miễn phí (trong 2 phút)
1. Tạo một kho lưu trữ (Repository) công khai mới trên GitHub (ví dụ: `da01-tra-cuu-the-thuc`).
2. Tải toàn bộ các tệp trong thư mục này (`index.html`, `sw.js`, `manifest.webmanifest`, thư mục `icons/`, thư mục `assets/`) lên nhánh `main`.
3. Vào **Settings → Pages → Build and deployment → Source: Deploy from a branch (`main` / `root`) → Save**. Sau 1 phút, GitHub cấp đường dẫn dạng `https://<ten-github>.github.io/da01-tra-cuu-the-thuc/`.

## Cập nhật liên kết QR trong App và lên Poster 3 cánh
- Thay link GitHub Pages chính thức vào `APP_SELF_QR` (QR góc phải trên bản Laptop) và 2 link chờ (`QR 2`, `QR 3`) trong `build_app.py` (dòng `43–78`) rồi chạy `py build_app.py`.
- Sau khi triển khai GitHub Pages, gắn đường dẫn thật vào `QR 4` của Poster 3 cánh (`Poster_3Canh_120x120cm/source/build_poster_3canh.py`) và lưu ảnh chụp màn hình điện thoại vào `Poster_DA01_Anti_Output/assets/app_mobile_screenshot.png`, chạy lại `py build_poster_3canh.py`.
"""
    with open(os.path.join(APP_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write(md)


def main():
    os.makedirs(APP_DIR, exist_ok=True)
    os.makedirs(APP_ASSETS, exist_ok=True)

    print("[1/5] Generating PWA icons and optimizing verified web assets...")
    build_pwa_icons()
    # Optimize web assets for fast 4G GitHub Pages loading (original high-DPI files remain untouched in Poster folder)
    logo_im = Image.open(os.path.join(POSTER_ASSETS, "logo_tk_circle.png")).convert("RGBA")
    logo_im.thumbnail((256, 256), Image.Resampling.LANCZOS)
    logo_im.save(os.path.join(APP_ASSETS, "logo_tk_circle.png"), "PNG", optimize=True)

    ev_im = Image.open(os.path.join(POSTER_ASSETS, "minh_chung_de_xuat_16_12.png")).convert("RGBA")
    ev_im.thumbnail((1100, 1100), Image.Resampling.LANCZOS)
    ev_im.save(os.path.join(APP_ASSETS, "minh_chung_de_xuat_16_12.png"), "PNG", optimize=True)

    print("[2/5] Extracting offline WOFF2 fonts (Be Vietnam Pro + JetBrains Mono) from khovan3d...")
    fonts_css = extract_offline_fonts_css()

    print("[3/5] Compiling 100% frozen dataset from DA01_SanPham_CHINH_THUC_20261205.zip...")
    dataset = compile_frozen_dataset()

    print("[4/5] Writing index.html, sw.js, manifest.webmanifest, README.md...")
    html_str = build_index_html(fonts_css, dataset)
    idx_path = os.path.join(APP_DIR, "index.html")
    with open(idx_path, "w", encoding="utf-8") as f:
        f.write(html_str)
    write_pwa_files()
    write_readme()

    print("\n=== DA01 GITHUB PAGES APP BUILD COMPLETE ===")
    print(f"  Folder     : {APP_DIR}")
    print(f"  index.html : {os.path.getsize(idx_path):,} bytes (100% offline-ready PWA!)")
    print(f"  SHA-256 db : {dataset['meta']['sha256']}")


if __name__ == "__main__":
    main()
