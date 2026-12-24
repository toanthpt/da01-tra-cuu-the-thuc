# -*- coding: utf-8 -*-
"""
Rút số để vẽ hình từ 36 tệp mùa giải gốc đã đóng băng ngày 05/12/2026 (kho QR 1).

Cách chạy: py nguon/rut_tep_goc.py "đường dẫn tới thư mục đã giải nén của kho QR 1"

Với mỗi ô trong 36 ô của Bảng 4, chương trình:
  1. Tính mã SHA-256 của tệp mùa giải, so với danh mục. Sai thì dừng.
  2. Đếm số lần đội hạng 1, 2, ..., n vô địch.
  3. Chép hạng của nhà vô địch trong 100 mùa đầu tiên.
  4. Đếm số lần đội mạnh nhất vô địch sau 20, 24, 29, ... mùa, để vẽ đường cho thấy tỉ lệ ổn định dần.
  5. So tỉ lệ f, hạng trung bình R và số trận với bảng tổng hợp đã đóng băng. Sai thì dừng.
Không chạy mô phỏng. Kết quả ghi vào du_lieu/RutTuTepGoc.json.
"""
import csv, hashlib, io, json, os, sys

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DU_LIEU = os.path.join(GOC, "du_lieu")
CHU = "0123456789abcdefghijklmnopqrstuvwxyz"  # hạng 10 viết là a, hạng 32 viết là w


def bang(duong):
    with open(duong, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def moc(N):
    """Các mốc số mùa, mốc sau gấp khoảng 1,2 lần mốc trước, mốc cuối là N."""
    o, x = [], 20.0
    while round(x) < N:
        o.append(round(x)); x *= 1.2
    return o + [N]


def main():
    kho = sys.argv[1]
    danh_muc = {r["tep"]: r["sha256"] for r in bang(os.path.join(DU_LIEU, "DanhMuc_SHA256_20261205.csv"))}
    ra = {}
    for r in bang(os.path.join(DU_LIEU, "TongHop_36o_KetLuan.csv")):
        n, N, tt, kb = int(r["n"]), int(r["N"]), r["the_thuc"], r["kich_ban"]
        duong = f'04_DuLieuGoc/{"N50" if N == 50000 else "TN0"}/TN0_{tt}_{kb}_n{n:02d}_seed{r["seed"]}.csv'
        with open(os.path.join(kho, *duong.split("/")), "rb") as f:
            b = f.read()
        if hashlib.sha256(b).hexdigest() != danh_muc[duong]:
            sys.exit(f"DỪNG: {duong} không khớp danh mục.")
        mua = list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
        hang = [int(m["thu_hang_vo_dich"]) for m in mua]
        dem = [hang.count(i) for i in range(1, n + 1)]
        can = {"LTT": n - 1, "BLT": 2 * n - 1, "VT": n * (n - 1) // 2}[tt]
        assert len(hang) == N and sum(dem) == N and all(int(m["so_tran"]) == can for m in mua), duong
        assert abs(dem[0] / N - float(r["f"])) < 1e-12 and abs(sum(hang) / N - float(r["Rtb"])) < 1e-9, duong
        luy, dan, m = 0, {}, set(moc(N))
        for i, h in enumerate(hang, 1):
            luy += h == 1
            if i in m:
                dan[i] = luy
        ra[f"{n}|{tt}|{kb}"] = dict(dem=dem, dau="".join(CHU[h] for h in hang[:100]), luy=[dan[i] for i in moc(N)])
    assert len(ra) == 36
    ten = os.path.join(DU_LIEU, "RutTuTepGoc.json")
    with open(ten, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(nguon="36 tệp mùa giải trong 04_DuLieuGoc, kho đóng băng ngày 05/12/2026", moc20000=moc(20000), moc50000=moc(50000), o=ra), f, ensure_ascii=False, separators=(",", ":"))
    print(f"Đã đọc 36 tệp, {sum(sum(c['dem']) for c in ra.values()):,} mùa giải; f và R của 36/36 ô khớp bảng tổng hợp. Ghi {os.path.getsize(ten) / 1024:.0f} KB.")


if __name__ == "__main__":
    main()
