#!/usr/bin/env python3
"""Soi lich dung TRUOC khi dung hinh: canh lap, rung, clip ngan hon cho can (se dung hinh), kem bang anh de xem mat.

    python khuon.py soi DU_AN            # chay tu khuon (nut / lenh thuong dung)
    python soi_lich.py DU_AN             # chay rieng
    python soi_lich.py DU_AN --cho-qua "v35:C0555"   # nguoi dung da xem va dong y giu canh nay

Bai hoc 26/12/2026 (video "Dau an 2026", hon 10 tieng cho 5 phut phim): canh lap, canh rung chi lo ra SAU khi ghep,
moi vong sua lai phai dung va ghep lai. Buoc nay chi doc lich.json va clip tho, chua dung gi, nen sua rat re.
Ket qua ghi vao soi.json kem dau van cua lich; khuon.py dung tu choi chay khi lich chua soi hoac chua dat.

May KHONG thay duoc: nguoi trong nen lam dieu ky cuc, canh xau, canh khong hop loi doc. Phai mo thu/soi-canh.jpg xem mat.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

RONG, CAO = 256, 144
SAT = 1.0          # hai khuc cung clip cach nhau duoi 1 s: nguoi xem thay nhu mot canh lap
NGUONG_RUNG = 1.5  # px o 320 rong (do_rung.py)
GIONG = 0.80       # tuong quan anh xam 32x18: hai khuc nhin nhu mot (may quay dung yen, cach xa trong clip van giong)
TEN = "soi.json"


def khuc(lich: dict) -> list[dict]:
    """Moi khuc hinh lay tu clip tho: ma canh, clip, vao, ra, kieu (canh | nen | anh), giay tren video.
    Chia thoi luong giong hinh.nguon_canh: khuc co "ra" giu dung do dai, con lai chia deu."""
    kq = []
    for m in lich["muc"]:
        t, dai = m["t0"], m["dai"]
        if m.get("clip") and m.get("ra") is not None:
            kq.append(dict(ma=m["id"], clip=m["clip"], vao=m["vao"], ra=m["ra"], kieu="canh", luc=t))
        if m.get("nen"):
            c = m["nen"]
            toc = c[2] if len(c) > 2 else 1
            kq.append(dict(ma=m["id"], clip=c[0], vao=c[1], ra=c[1] + dai * toc, kieu="nen", luc=t))
        cs = m.get("canh") or []
        co = {i: (c[7] - c[1]) / c[2] for i, c in enumerate(cs) if c[0] not in ("anh", "the") and len(c) > 7}
        if sum(co.values()) > dai + 0.04 or (len(co) == len(cs) and sum(co.values()) < dai - 0.04):
            co = {}
        tu_do = (dai - sum(co.values())) / max(1, len(cs) - len(co))
        for i, c in enumerate(cs):
            d = co.get(i, tu_do)
            if c[0] == "anh":
                k = dict(clip=c[1], vao=c[2], ra=c[2], kieu="anh")
            elif c[0] == "the":
                k = dict(clip=c[2], vao=c[3], ra=c[3] + d, kieu="nen")
            else:
                k = dict(clip=c[0], vao=c[1], ra=c[1] + d * c[2], kieu="canh")
            kq.append(dict(ma=m["id"], luc=t, **k))
            t += d
    return kq


def mmss(t: float) -> str:
    return f"{int(t // 60)}:{int(t % 60):02d}"


def tim_lap(ks: list[dict]) -> tuple[list[tuple[str, str]], list[str]]:
    """(loi, nhac). Loi: hai canh ro (canh/anh) cung clip chong nhau hoac cach duoi SAT giay.
    Nhac: nen mo sau the trung khuc voi noi khac (kho nhan ra hon, van nen doi neu con clip)."""
    loi, nhac = [], []
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            if a["clip"] != b["clip"] or a["vao"] >= b["ra"] + SAT or b["vao"] >= a["ra"] + SAT:
                continue
            if a["ma"] == b["ma"] and abs(b["vao"] - a["ra"]) < 0.05:
                continue  # cung canh, noi tiep lien mach
            chong = min(a["ra"], b["ra"]) - max(a["vao"], b["vao"])
            kieu = f"trùng {chong:.1f} s" if chong > 0 else f"chỉ cách nhau {-chong:.1f} s trong clip"
            chu = (f"{b['ma']} ({mmss(b['luc'])}) và {a['ma']} ({mmss(a['luc'])}) cùng lấy {a['clip']}, {kieu}")
            if "nen" in (a["kieu"], b["kieu"]):
                nhac.append("nền mờ: " + chu)
            else:
                loi.append((f"{b['ma']}:{b['clip']}", "LẶP: " + chu))
    return loi, nhac


def do_dai_clip(p: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def dau_van(lich: dict) -> str:
    """Chi doi khi hinh doi: sua chu, tieng khong bat soi lai."""
    ks = [[k["ma"], k["clip"], round(k["vao"], 2), round(k["ra"], 2), k["kieu"]] for k in khuc(lich)]
    return hashlib.sha1(json.dumps(ks).encode()).hexdigest()[:16]


def lay_khung(ks: list[dict], tim) -> list[list]:
    """3 khung (dau, giua, cuoi) 256x144 cua moi khuc ro."""
    import numpy as np
    kq = []
    for k in ks:
        d, f = k["ra"] - k["vao"], []
        for p in ((0.5,) if k["kieu"] == "anh" else (0.05, 0.5, 0.92)):
            b = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-ss", f"{k['vao'] + d * p:.2f}", "-i",
                                str(tim(k["clip"])), "-frames:v", "1", "-vf", f"scale={RONG}:{CAO}", "-pix_fmt", "rgb24",
                                "-f", "rawvideo", "-"], capture_output=True).stdout
            if len(b) == RONG * CAO * 3:
                f.append(np.frombuffer(b, np.uint8).reshape(CAO, RONG, 3))
        kq.append(f)
    return kq


def tim_giong(ks: list[dict], khung: list[list]) -> list[tuple[str, str]]:
    """Moi cap khuc ro o hai canh khac nhau ma hinh gan nhu mot, du khac clip hay cach xa trong clip."""
    import numpy as np

    def vec(f):
        g = f[:int(CAO * 0.82)].astype(np.float32).mean(axis=2)  # bo dai duoi: phu de cu
        h, w = g.shape[0] // 6 * 6, g.shape[1]
        v = g[:h].reshape(h // 6, 6, w // 8, 8).mean(axis=(1, 3)).ravel()
        return (v - v.mean()) / (v.std() + 1e-6)

    V = [[vec(f) for f in fs] for fs in khung]
    loi = []
    for i, a in enumerate(ks):
        for j in range(i + 1, len(ks)):
            b = ks[j]
            if a["ma"] == b["ma"]:
                continue
            x = max((float(np.dot(p, q) / len(p)) for p in V[i] for q in V[j]), default=0.0)
            if x >= GIONG:
                loi.append((f"{b['ma']}:{b['clip']}", f"GIỐNG HÌNH: {b['ma']} ({mmss(b['luc'])}, {b['clip']}) và "
                                                      f"{a['ma']} ({mmss(a['luc'])}, {a['clip']}), giống {x:.2f}"))
    return loi


def bang_anh(ks: list[dict], khung: list[list], ra: Path) -> None:
    """Bang de xem mat: moi khuc ro 3 khung, co ma canh + giay."""
    from PIL import Image, ImageDraw
    moi_hang = 2
    hang = (len(ks) + moi_hang - 1) // moi_hang
    tam = Image.new("RGB", (moi_hang * (3 * RONG + 12), max(1, hang) * (CAO + 18)), "white")
    ve = ImageDraw.Draw(tam)
    for n, (k, fs) in enumerate(zip(ks, khung)):
        x0, y0 = n % moi_hang * (3 * RONG + 12), n // moi_hang * (CAO + 18)
        ve.text((x0 + 4, y0 + 3), f"{k['ma']}  {mmss(k['luc'])}  {k['clip']}  {k['vao']:.1f}-{k['ra']:.1f}", fill="black")
        for j, f in enumerate(fs):
            tam.paste(Image.fromarray(f), (x0 + j * RONG, y0 + 18))
    ra.parent.mkdir(exist_ok=True)
    tam.save(ra, quality=88)


def soi(du_an: Path, cho_qua: list[str] = (), do_clip=None, anh=True) -> int:
    from khuon_dung import bang
    lich = json.loads((du_an / "lich.json").read_text(encoding="utf-8"))
    p = du_an / TEN
    cu = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    qua = sorted(set(cu.get("cho_qua", [])) | set(cho_qua))
    if do_clip is None:
        from do_rung import do_clip
    ks = khuc(lich)

    def tim(ten):
        return bang.tim_clip(lich.get("chung") or {}, du_an, ten)

    loi, nhac = tim_lap(ks)
    for k in ks:
        ma = f"{k['ma']}:{k['clip']}"
        f = tim(k["clip"])
        if f is None:
            loi.append((ma, f"THIẾU CLIP: {k['ma']} cần {k['clip']}"))
            continue
        if k["kieu"] == "anh":
            continue
        thieu = k["ra"] - do_dai_clip(f)
        if thieu > 0.1:
            chu = f"NGẮN: {k['ma']} ({mmss(k['luc'])}) {k['clip']} hết sớm {thieu:.1f} s, cuối cảnh sẽ đứng hình"
            nhac.append("nền mờ: " + chu) if k["kieu"] == "nen" else loi.append((ma, chu))
        if k["kieu"] == "canh":
            r = do_clip(str(f), k["vao"], k["ra"])
            if len(r) and max(r) >= NGUONG_RUNG:
                i = max(range(len(r)), key=lambda x: r[x])
                loi.append((ma, f"RUNG: {k['ma']} ({mmss(k['luc'] + i / 10)}) {k['clip']} giây {k['vao'] + i / 10:.1f}, "
                                f"rung {max(r):.1f} (ngưỡng {NGUONG_RUNG})"))
    if anh:
        ro = [k for k in ks if k["kieu"] != "nen" and tim(k["clip"])]
        kh = lay_khung(ro, tim)
        da_co = {x[0] for x in loi if x[1].startswith("LẶP")}
        loi += [x for x in tim_giong(ro, kh) if x[0] not in da_co]
        bang_anh(ro, kh, du_an / "thu" / "soi-canh.jpg")
        print(f"Bảng ảnh để xem mắt: {du_an / 'thu' / 'soi-canh.jpg'}")
    con = [x for x in loi if x[0] not in qua]
    for ma, chu in loi:
        print(("  (anh đã cho qua) " if ma in qua else "  LỖI ") + chu + f"   [{ma}]")
    for chu in nhac:
        print("  nhắc: " + chu)
    p.write_text(json.dumps(dict(dau_van=dau_van(lich), dat=not con, loi=[c for _, c in con], loi_ma=[list(x) for x in con], nhac=nhac, cho_qua=qua),
                            ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"SOI: {'ĐẠT' if not con else 'CHƯA ĐẠT'} · {len(ks)} khúc · {len(con)} lỗi · {len(nhac)} nhắc")
    return 1 if con else 0


def chan_dung(du_an: Path, lich: dict) -> str | None:
    """Ly do khong cho dung, hoac None khi duoc dung."""
    p = du_an / TEN
    if not p.exists():
        return "Chưa soi cảnh. Chạy: khuon.py soi (dò lặp, rung, hết clip) rồi mới dựng."
    s = json.loads(p.read_text(encoding="utf-8"))
    if s.get("dau_van") != dau_van(lich):
        return "Cảnh đã đổi sau lần soi trước. Chạy lại: khuon.py soi."
    if not s.get("dat"):
        return "Soi cảnh chưa đạt:\n  " + "\n  ".join(s.get("loi", []))
    return None


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("du_an", type=Path)
    ap.add_argument("--cho-qua", action="append", default=[], metavar="MA:CLIP", help="người dùng đã xem và đồng ý giữ")
    a = ap.parse_args(argv)
    return soi(a.du_an, a.cho_qua)


if __name__ == "__main__":
    raise SystemExit(main())
