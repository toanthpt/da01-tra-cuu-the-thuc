# -*- coding: utf-8 -*-
"""
Tạo tệp index.html và sw.js của trang tra cứu DA01 từ các tệp CSV đã đóng băng ngày 05/12/2026.

Cách chạy (không bắt buộc, chỉ khi muốn tạo lại trang):
    py nguon/tao_app.py

Chương trình làm bốn việc:
  1. Tính mã SHA-256 của tệp danh mục, so với mã in trên poster (e377bcb5...c837). Sai thì dừng.
  2. Tính mã SHA-256 của từng tệp CSV trong thư mục du_lieu, so với danh mục. Sai thì dừng.
  3. Đọc số liệu. Số hiển thị ở Bảng 7 lấy nguyên văn từ BangVIIf_TraCuu.csv, không làm tròn lại.
     Số để vẽ ba hình trong hộp "Số liệu gốc" lấy từ RutTuTepGoc.json (do rut_tep_goc.py rút từ tệp mùa giải gốc).
  4. Ghép số liệu, phông chữ, biểu tượng và mẫu giao diện (mau_index.html), chương trình (chuong_trinh.js) thành index.html.
Không chạy mô phỏng, không tạo số F mới.
"""
import base64, csv, hashlib, io, json, math, os, re, sys
from decimal import Decimal as D, ROUND_HALF_UP

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))       # thư mục chứa index.html
NGUON, DU_LIEU = os.path.join(GOC, "nguon"), os.path.join(GOC, "du_lieu")
DANH_MUC, MA_DANH_MUC = "DanhMuc_SHA256_20261205.csv", "e377bcb5c680cf63913ba50233cf6e1bdac9758d9635e7b7886f71d02cc8c837"
PHIEN_BAN, NGAY_BAN = "3.0", "23/12/2026"
DIA_CHI = "https://toanthpt.github.io/da01-tra-cuu-the-thuc/"
HO_SO = [
    ("QR 1", "Kho dữ liệu và mã nguồn đóng băng", "269 tệp: dữ liệu gốc, mã Python v1.0, danh mục mã SHA-256.", "https://drive.google.com/drive/folders/1uX4nNEqTOGr3qobf8Xg0sh7rCiwdWf6E?usp=sharing"),
    ("QR 2", "Sổ nhật ký nghiên cứu", "90 trang, thầy hướng dẫn ký xác nhận 6 lần.", "https://drive.google.com/file/d/1_gKkAOKyrfMmG8wjRZm4z75oy9Vp0mAc/view?usp=sharing"),
    ("QR 3", "Bảng tra cứu và văn bản đề xuất", "Bảng 7 đầy đủ, quy tắc 4 bước, ý kiến của Đoàn trường ngày 16/12/2026.", "https://drive.google.com/file/d/1KJYr2Ba8HaBAEkBjICXkZiCAggaP2d_9/view?usp=sharing"),
]
TEP = ["BangVIIf_TraCuu", "GT1", "GT2", "GT3", "GT4", "BangVIa_ChinhXac", "TongHop_36o_KetLuan", "TN1", "TN2", "BangIVb_KetLuan", "KiemChung_KC1_KC7", "KC5_KC8_KC9"]


def lam(x, k):
    """Làm tròn theo quy ước SGK (chữ số bỏ đi từ 5 trở lên thì tăng), làm một lần từ số gốc, trả về chữ kiểu Việt Nam."""
    q = D(str(x)).quantize(D(1).scaleb(-k), rounding=ROUND_HALF_UP)
    return f"{q:.{k}f}".replace(".", ",")


def doc_byte(ten):
    with open(os.path.join(DU_LIEU, ten), "rb") as f:
        return f.read()


def bang(b):
    return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))


def doc_du_lieu():
    b = doc_byte(DANH_MUC)
    if hashlib.sha256(b).hexdigest() != MA_DANH_MUC:
        sys.exit("DỪNG: tệp danh mục không khớp mã SHA-256 in trên poster.")
    danh_muc = {r["tep"]: r for r in bang(b)}
    T, tep = {}, [dict(ten=DANH_MUC, duong="06_NhatKy/" + DANH_MUC, byte=len(b), ma=MA_DANH_MUC)]
    for t in TEP:
        duong = f"05_PhanTich/{t}.csv"; b = doc_byte(t + ".csv"); ma = hashlib.sha256(b).hexdigest()
        if ma != danh_muc[duong]["sha256"]:
            sys.exit(f"DỪNG: {t}.csv không khớp danh mục đóng băng.")
        T[t] = bang(b); tep.append(dict(ten=t + ".csv", duong=duong, byte=len(b), ma=ma))

    # Bảng 7, nguyên văn
    bang7 = {}
    for r in T["BangVIIf_TraCuu"]:
        bang7[f'{r["Số đội"]}|{r["Thể thức"]}'] = dict(M=int(r["Số trận M"]), **{k: r[f"F (%) {k}"].strip() for k in ("K1", "K2", "K3")})
    assert len(bang7) == 12

    # giá trị tính chính xác ở giải 4 đội
    cx = {r["kich_ban"]: dict(LTT=r["LTT (%)"], VT=r["VT_L1 (%)"], DD=r["VT_L2 (%)"], PO=r["VT_L3 (%)"], BLT=r["BLT (%)"]) for r in T["BangVIa_ChinhXac"]}

    # 36 ô của Bảng 4
    o = {}
    for r in T["TongHop_36o_KetLuan"]:
        n, N, f = int(r["n"]), int(r["N"]), float(r["f"]); them = N == 50000
        duoi_tep = f'TN0_{r["the_thuc"]}_{r["kich_ban"]}_n{n:02d}_seed{r["seed"]}.csv'
        duong = f'04_DuLieuGoc/{"N50" if them else "TN0"}/{duoi_tep}'
        assert duong in danh_muc, duong
        h = 1.96 * math.sqrt(f * (1 - f) / N)
        assert abs(h - (float(r["KTC_tren"]) - float(r["KTC_duoi"])) / 2) < 1e-9, r
        assert abs((f - 1 / n) / (1 - 1 / n) - float(r["Fc"])) < 1e-9, r
        c = dict(k=int(r["k"]), N=N, seed=int(r["seed"]), f=f, f3=lam(D(r["f"]) * 100, 3), duoi=lam(D(r["KTC_duoi"]) * 100, 3 if n == 4 else 2), tren=lam(D(r["KTC_tren"]) * 100, 3 if n == 4 else 2), h4=lam(h, 4),
                 Fc=lam(r["Fc"], 3), R=lam(r["Rtb"], 2), tau=lam(D(r["tau"]) * 100, 1), tep=duong, ma=danh_muc[duong]["sha256"])
        if n == 4:  # F hiển thị là số tính chính xác, nên Fc cũng phải tính từ số đó
            c["FcCx"] = lam((D(cx[r["kich_ban"]][r["the_thuc"]].replace(",", ".")) / 100 - D("0.25")) / D("0.75"), 3)
        o[f'{n}|{r["the_thuc"]}|{r["kich_ban"]}'] = c
    assert len(o) == 36
    for r in T["KC5_KC8_KC9"]:  # KC9: ô mô phỏng 4 đội nào có khoảng tin cậy không chứa giá trị chính xác
        x = re.match(r"ô \d+ \(TN0\): (\w+) · (K\d) · 4 đội$", r["noi_dung"])
        if r["ma"] == "KC9" and x:
            o[f"4|{x.group(1)}|{x.group(2)}"]["ngoai"] = int(r["dat"] != "trong KTC")
    assert sum("ngoai" in c for c in o.values()) == 9
    # Bảng 7 phải trùng số gốc làm tròn một lần
    for k, c in o.items():
        n, tt, kb = k.split("|"); chu = bang7[f"{n}|{tt}"][kb]
        dung = cx[kb][tt] + " (chính xác)" if n == "4" else f'{lam(D(str(c["f"])) * 100, 1)} ± {lam(1.96 * math.sqrt(c["f"] * (1 - c["f"]) / c["N"]) * 100, 1)}'
        assert chu == dung, (k, chu, dung)

    gt1 = {}
    for r in T["GT1"]:
        kb, n, a, b_ = re.match(r"(K\d) · (\d+) đội: F_(\w+) > F_(\w+)$", r["phep_so"]).groups()
        gt1[f"{n}|{kb}|{a}>{b_}"] = [r["d ± h"].replace(" điểm %", "").replace("-", "−"), r["dau"]]
    assert len(gt1) == 18
    tn1 = {}
    for r in T["TN1"]:
        tn1.setdefault(r["cau_hinh"], {})[r["luat_phu"]] = dict(f=float(r["f"]), F=lam(D(r["f"]) * 100, 1), them=lam(D(r["M_tb"]) - D(r["M0"]), 2), Mtb=lam(r["M_tb"], 2))
    gt4 = {r["phep_so"].split(":")[0]: [r["d ± h"].replace(" điểm %", ""), r["dau"]] for r in T["GT4"]}
    tn2 = {r["cach_boc"]: dict(f=float(r["f"]), F=lam(D(r["f"]) * 100, 2)) for r in T["TN2"]}
    a, b_ = (float(tn2[k]["f"]) for k in ("S1", "S0")); tn2["hieu"] = [f'{lam((a - b_) * 100, 1)} ± {lam(196 * math.sqrt((a * (1 - a) + b_ * (1 - b_)) / 20000), 1)}', "✓"]
    # GT2: mức hơn D của vòng tròn so với loại trực tiếp, theo số đội và kịch bản
    gt2 = {}
    for r in T["GT2"]:
        n = r["phep_so"].split(" đội")[0]
        for kb, d in re.findall(r"D\((K\d)\) = ([\d,]+)", r["phep_so"]):
            assert gt2.setdefault(n, {}).setdefault(kb, d) == d
    assert sorted(gt2) == ["16", "32", "8"] and all(len(v) == 3 for v in gt2.values())
    # Kiểm chứng: độ lệch của mô phỏng so với giá trị đúng, tính bằng số lần sai số chuẩn
    so = lambda x: float(x.replace(",", "."))
    kc = []
    for ma, ten, mp, chuan, dat in [(r["ma"], r["kiem_tra"], r["mo_phong"], r["chuan"], r["dat"] == "ĐẠT") for r in T["KiemChung_KC1_KC7"]] + [(r["ma"], r["noi_dung"], r["ket_qua"], r["chuan"], r["dat"] == "trong KTC") for r in T["KC5_KC8_KC9"]]:
        m = re.match(r"([\d,]+) \[([\d,]+); ([\d,]+)\]$", mp)
        if not m or "chạy lại" in ten:
            continue
        x, a, b_ = map(so, m.groups()); p = re.match(r"(?:F ≈ |chính xác )?(\d+)/(\d+)|(?:F ≈ |chính xác )([\d,]+)", chuan)
        c = {"KC1": 1 / 1.9, "KC3": 2079937 / 4944264}.get(ma) or (int(p.group(1)) / int(p.group(2)) if p.group(1) else so(p.group(3)))
        sai_so = math.sqrt(x * (1 - x) / 20000)  # mỗi phép chạy 20 000 mùa (KC1: 20 000 trận)
        assert abs(x - 1.96 * sai_so - a) < 1.01e-4 and abs(x + 1.96 * sai_so - b_) < 1.01e-4, (ten, mp)
        assert dat == (abs(x - c) <= 1.96 * sai_so), (ten, mp, c)
        kc.append(dict(ma=ma, ten=ten.replace(" - so với lời giải tay", "").replace(" - liệt kê đủ 64 khả năng", "").replace(" - xét đủ 40320 cách bốc thăm", "").replace(", mọi đội bằng nhau", ", mọi đội ngang sức"), x=mp, c=lam(c, 4), z=round((x - c) / sai_so, 3), dat=int(dat)))
    assert len(kc) == 28 and sum(1 - k["dat"] for k in kc) == 2, len(kc)
    # Số rút từ tệp mùa giải gốc: phải cho lại đúng f và hạng trung bình đã đóng băng
    rut = json.loads(doc_byte("RutTuTepGoc.json"))
    for k, r in rut["o"].items():
        c = o[k]; N = c["N"]
        assert sum(r["dem"]) == N and r["luy"][-1] == r["dem"][0] and abs(r["dem"][0] / N - c["f"]) < 1e-12 and lam(D(sum((i + 1) * x for i, x in enumerate(r["dem"]))) / N, 2) == c["R"], k
        assert len(r["dau"]) == 100 and len(r["luy"]) == len(rut[f"moc{N}"])
        c.update(dem=r["dem"], dau=r["dau"], luy=r["luy"])
    moc = {"20000": rut["moc20000"], "50000": rut["moc50000"]}
    kl = [dict(ma=r["Giả thuyết"], n=int(r["Số phép so"]), t=int(r["Số ✓"]), h=int(r["Số ?"]), c=int(r["Số ✗"]), kl=r["Kết luận"]) for r in T["BangIVb_KetLuan"]]
    return dict(ngay="05/12/2026", soTep=len(danh_muc), byte=sum(int(r["kich_thuoc_byte"]) for r in danh_muc.values()), ma=MA_DANH_MUC,
                bang7=bang7, cx=cx, o=o, gt1=gt1, gt2=gt2, tn1=tn1, gt4=gt4, tn2=tn2, kl=kl, kc=kc, moc=moc, tep=tep)


def phong_chu():
    """Nhúng phông Be Vietnam Pro (giấy phép SIL OFL) đã rút gọn, để trang mở được khi không có mạng."""
    vung = {"latin": "U+20-7E,U+A0-FF,U+2013-2026,U+2212", "vietnamese": "U+102-103,U+110-111,U+128-129,U+168-169,U+1A0-1A1,U+1AF-1B0,U+300-323,U+1EA0-1EF9"}
    o = []
    for w in (400, 600, 800):
        for s, u in vung.items():
            with open(os.path.join(NGUON, "phong_chu", f"BeVietnamPro-{w}-{s}.woff2"), "rb") as f:
                o.append(f'@font-face{{font-family:"Be Vietnam Pro";font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{base64.b64encode(f.read()).decode()}) format("woff2");unicode-range:{u}}}')
    return "\n".join(o)


def main():
    dl = doc_du_lieu()
    with open(os.path.join(NGUON, "mau_index.html"), encoding="utf-8") as f:
        m = f.read()
    with open(os.path.join(NGUON, "chuong_trinh.js"), encoding="utf-8") as f:
        m = m.replace("/*[[CHUONG_TRINH]]*/", f.read())
    with open(os.path.join(NGUON, "thu_vien_qr.js"), encoding="utf-8") as f:
        qr = f.read()
    with open(os.path.join(NGUON, "bieu_tuong.svg.txt"), encoding="utf-8") as f:
        bt = f.read()
    thay = {"/*[[PHONG_CHU]]*/": phong_chu(), "/*[[DU_LIEU]]*/null": json.dumps(dl, ensure_ascii=False, separators=(",", ":")), "/*[[THU_VIEN_QR]]*/": qr, "<!--[[BIEU_TUONG]]-->": bt, "/*[[HO_SO]]*/null": json.dumps(HO_SO, ensure_ascii=False),
            "[[PHIEN_BAN]]": PHIEN_BAN, "[[NGAY_BAN]]": NGAY_BAN, "[[DIA_CHI]]": DIA_CHI}
    for a, b in thay.items():
        assert a in m, a
        m = m.replace(a, b)
    con = re.findall(r"\[\[[A-Z_]+\]\]", m)
    assert not con, con
    with open(os.path.join(GOC, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(m)
    with open(os.path.join(NGUON, "mau_sw.js"), encoding="utf-8") as f:
        sw = f.read().replace("[[PHIEN_BAN]]", PHIEN_BAN).replace("[[NGAY]]", "-".join(reversed(NGAY_BAN.split("/")))).replace("[[TEP_DU_LIEU]]", ",\n  ".join(f"'./du_lieu/{t['ten']}'" for t in dl["tep"] + [dict(ten="RutTuTepGoc.json")]))
    with open(os.path.join(GOC, "sw.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write(sw)
    print(f"Đã tạo index.html ({os.path.getsize(os.path.join(GOC, 'index.html')) / 1024:.0f} KB) và sw.js, phiên bản {PHIEN_BAN}. {len(dl['tep'])} tệp dữ liệu đều khớp mã SHA-256; 36/36 ô khớp Bảng 7.")


if __name__ == "__main__":
    main()
