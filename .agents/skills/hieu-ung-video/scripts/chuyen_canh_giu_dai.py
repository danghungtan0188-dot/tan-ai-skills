"""Chuyen canh KHONG lam doi do dai phim: doi 8 khung cuoi canh truoc + 8 khung dau canh sau, nen loi doc khong bi lech.

Khac chuyen_canh.py (xfade chong hai clip len nhau: phim ngan di moi cho noi). Dung khi loi doc, phu de da khop tung canh.

    python chuyen_canh_giu_dai.py THU_MUC_CANH THU_MUC_RA --canh v1 v2 v3 v4 --kieu mo zoom khoi        # 3 cho noi cua 4 canh
    python chuyen_canh_giu_dai.py THU_MUC_CANH --bang bang.jpg --canh v1 v2                             # 5 kieu tren canh THAT, gui nguoi dung chon
    (them --xem: in viec se lam, khong render)

Kieu: mo (mac dinh, hop bai nghiem tuc) | zoom | vut (lia nhanh) | sang (anh sang am loe) | khoi (khoi cheo xanh do kieu dai) | cat (cat thang)
Ghi tung canh rieng vao THU_MUC_RA (khong ghi de canh goc): mot canh loi thi lam lai mot canh; khong gop het vao mot lenh ffmpeg dai
(02/01/2027: mot lenh chong 23 dai lua + 53 chuyen canh bi treo, tach tung canh thi chay het).
Canh vao: cung khung hinh, cung so hinh/giay, dai tu 17 khung tro len. Canh ra khong co tieng (tieng tron rieng cho ca phim).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

cv2.setNumThreads(2)
NUA = 8                 # so khung moi ben
N = 2 * NUA
KIEU = ("mo", "zoom", "vut", "sang", "khoi")


def _em(x):
    return x * x * (3 - 2 * x)


def _zoom(g, s):
    h, w = g.shape[:2]
    return cv2.warpAffine(g, np.float32([[s, 0, w / 2 * (1 - s)], [0, s, h / 2 * (1 - s)]]), (w, h), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_REFLECT)


def _tia(g, s, k):
    """Nhoe huong tam."""
    return _zoom(g, s) if k < .004 else np.mean([_zoom(g, s * (1 + k * i / 5)) for i in range(6)], 0, dtype=np.float32)


def tron(kieu: str, a, b, p: float):
    """Khung giua canh a va canh b tai tien do p (0..1)."""
    h, w = a.shape[:2]
    a, b, e = a.astype(np.float32), b.astype(np.float32), _em(p)
    if kieu == "mo":
        o = a * (1 - e) + b * e
    elif kieu == "zoom":
        d, q = 4 * p * (1 - p), _em(float(np.clip((p - .3) / .4, 0, 1)))
        o = _tia(a, 1 + .35 * p * p, .10 * d) * (1 - q) + _tia(b, 1 + .25 * (1 - p) ** 2, .10 * d) * q
    elif kieu == "vut":      # hai canh noi lien, nhoe ngang theo toc do
        x = int(round(e * w))
        o = cv2.blur(np.hstack([a, b])[:, x:x + w], (max(1, int(6 * p * (1 - p) * w / N * 1.3) | 1), 1))
    else:
        k = w / 1920
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / k
        ch = xx + yy * .55
        cm = 1920 + h / k * .55
        if kieu == "sang":
            d, m = float(np.sin(np.pi * p) ** 2), a * (1 - e) + b * e
            lo = np.exp(-((ch - (p * 1.5 - .25) * cm) / 520) ** 2)[..., None] * d
            o = m + (255 - m) * np.clip(.9 * lo + .28 * d, 0, 1) * np.float32([.93, .98, 1])
        elif kieu == "khoi":
            s = ch - (-700 + p * (cm + 1400))
            o = np.where((s < 0)[..., None], b, a)
            for dau, cuoi, mau in ((-330, 330, (52, 92, 12)), (-470, -330, (38, 28, 196)), (330, 400, (38, 28, 196))):
                bong = .86 + .28 * np.clip((s - dau) / (cuoi - dau), 0, 1)
                o = np.where(((s >= dau) & (s < cuoi))[..., None], np.float32(mau) * bong[..., None], o)
            for x in (-330, 330):
                o = np.where((np.abs(s - x) < 5)[..., None], np.float32([245, 248, 250]), o)
            o = o * (1 - (np.clip(1 - np.abs(s - 400) / 70, 0, 1) * (s >= 400) * .45)[..., None])
        else:
            raise ValueError(f"không có kiểu '{kieu}'")
    return o.clip(0, 255).astype(np.uint8)


def doc(p: Path) -> tuple[int, int, int, float]:
    v = cv2.VideoCapture(str(p))
    return int(v.get(7)), int(v.get(3)), int(v.get(4)), v.get(5)


def mep(p: Path, cuoi: bool) -> list:
    """8 khung dau (cuoi=False) hoac 8 khung cuoi cua canh."""
    v = cv2.VideoCapture(str(p))
    if cuoi:
        v.set(1, int(v.get(7)) - NUA)
    ra = []
    while len(ra) < NUA:
        ok, g = v.read()
        if not ok:
            break
        ra.append(g)
    if not ra:
        raise ValueError(f"{p}: không đọc được khung")
    return ra + [ra[-1]] * (NUA - len(ra))


def noi(a: Path, b: Path, kieu: str) -> list:
    """16 khung quanh cho noi: 8 khung dau thay cuoi canh a, 8 khung sau thay dau canh b."""
    x, y = mep(a, True), mep(b, False)
    x, y = x + [x[-1]] * NUA, [y[0]] * NUA + y
    return [tron(kieu, x[j], y[j], (j + .5) / N) for j in range(N)]


def lam_canh(vao: Path, ra: Path, dau: list | None, duoi: list | None) -> int:
    n, w, h, fps = doc(vao)
    v, j = cv2.VideoCapture(str(vao)), 0
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", f"{fps:g}", "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                          "-color_trc", "bt709", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "2", str(ra)], stdin=subprocess.PIPE)
    while True:
        ok, g = v.read()
        if not ok:
            break
        if dau and j < NUA:
            g = dau[j]
        elif duoi and j >= n - NUA:
            g = duoi[min(NUA - 1, j - (n - NUA))]
        p.stdin.write(g.tobytes())
        j += 1
    p.stdin.close()
    if p.wait() or j != n:
        raise SystemExit(f"{vao.name}: ghi {j}/{n} khung, ffmpeg mã {p.returncode}")
    return j


def lam(vao: Path, ra: Path, canh: list[str], kieu: list[str]) -> int:
    tep = [vao / f"{c}.mp4" for c in canh]
    ra.mkdir(parents=True, exist_ok=True)
    dau, tong = None, 0
    for i, t in enumerate(tep):
        sau = None
        if i + 1 < len(tep) and kieu[i] != "cat":
            sau = noi(t, tep[i + 1], kieu[i])
        tong += lam_canh(t, ra / t.name, dau, sau[:NUA] if sau else None)
        print(f"{t.stem}: xong{f', sang {canh[i + 1]} kiểu {kieu[i]}' if i + 1 < len(tep) else ''}", flush=True)
        dau = sau[NUA:] if sau else None
    return tong


def bang(a: Path, b: Path, ra: Path) -> None:
    hang = []
    for k in KIEU:
        g = np.hstack([cv2.resize(x, (320, 180), interpolation=cv2.INTER_AREA) for x in noi(a, b, k)[1::3][:5]])
        cv2.rectangle(g, (0, 0), (90, 30), (0, 0, 0), -1)
        cv2.putText(g, k, (8, 22), 0, .7, (0, 255, 255), 2, 16)
        hang.append(g)
    cv2.imencode(".jpg", np.vstack(hang), [1, 90])[1].tofile(str(ra))


def loi_vao(vao: Path, canh: list[str], kieu: list[str]) -> list[str]:
    loi = [f"thiếu {vao / c}.mp4" for c in canh if not (vao / f"{c}.mp4").is_file()]
    if len(canh) < 2:
        loi.append("cần từ 2 cảnh")
    if len(kieu) != len(canh) - 1:
        loi.append(f"{len(canh)} cảnh có {len(canh) - 1} chỗ nối, nhưng ghi {len(kieu)} kiểu")
    loi += [f"không có kiểu '{k}' (chọn: {', '.join(KIEU)}, cat)" for k in kieu if k not in (*KIEU, "cat")]
    if loi:
        return loi
    d = [doc(vao / f"{c}.mp4") for c in canh]
    loi += [f"{c}: khung {x[1]}x{x[2]} {x[3]:g} hình/giây, khác cảnh đầu" for c, x in zip(canh, d) if (x[1:3], round(x[3], 2)) != (d[0][1:3], round(d[0][3], 2))]
    return loi + [f"{c}: chỉ {x[0]} khung, cần trên {N}" for c, x in zip(canh, d) if x[0] <= N]


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vao", type=Path)
    ap.add_argument("ra", type=Path, nargs="?")
    ap.add_argument("--canh", nargs="+", required=True, help="tên cảnh theo thứ tự phim, không có .mp4")
    ap.add_argument("--kieu", nargs="+", default=[], help="kiểu từng chỗ nối; một kiểu thì dùng cho mọi chỗ")
    ap.add_argument("--bang", type=Path)
    ap.add_argument("--xem", action="store_true")
    a = ap.parse_args(argv)
    kieu = (a.kieu or ["mo"]) * (len(a.canh) - 1) if len(a.kieu) < 2 else a.kieu
    loi = loi_vao(a.vao, a.canh, kieu)
    if not a.bang and (a.ra is None or a.ra.resolve() == a.vao.resolve()):
        loi.append("cần thư mục ra khác thư mục cảnh gốc")
    for x in loi:
        print("LỖI:", x)
    if loi:
        return 1
    if a.xem:
        print("chạy thử, chưa ghi gì:", " ".join(f"{c} -[{k}]-" for c, k in zip(a.canh, kieu)), a.canh[-1])
        return 0
    if a.bang:
        bang(a.vao / f"{a.canh[0]}.mp4", a.vao / f"{a.canh[1]}.mp4", a.bang)
        print("bảng 5 kiểu:", a.bang)
        return 0
    print("tổng", lam(a.vao, a.ra, a.canh, kieu), "khung, bằng đúng bản gốc")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
