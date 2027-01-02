"""Dai lua vang trong mo uon song o goc khung hinh (dai truyen hinh, video Tet), moi canh mot cach chuyen dong khac nhau.

Nguoi dung duyet 02/01/2027 trong phong su Cong an xa (23 canh ngoai troi): "dai lua vang chuyen dong",
"nen linh dong chuyen dong khac nhau giua cac canh", "ko dung 1 cach chuyen dong".

    python lua_vang.py --bang khung1.jpg [khung2.jpg ...] --ra bang.jpg        # B1: 4 kieu tren khung hinh THAT, gui nguoi dung chon
    python lua_vang.py --gan canh.mp4 --ra canh-lua.mp4 --goc tren --hat 3     # B2: gan vao mot canh, so khung giu nguyen
    python lua_vang.py --giay 5 --ra lua.mov --goc ca-hai --hat 1              # chi dai lua, nen trong suot
    (them --xem: in viec se lam, khong render)

--goc  ca-hai | tren | duoi; --guong lat trai phai. Chon goc KHONG co mat nguoi, co, bang hieu, chu, logo.
--hat  so bat ky: moi so mot chuyen dong rieng (chieu chay, nhip, do uon, do xoan, cach cuon vao). Hai canh ke nhau dung hai so lien nhau.
Chi khung 16:9 (ve o 1920x1080 roi thu/phong theo canh). Do that: khoang 0,5 giay may moi khung; mot luc chi chay mot lenh.
KHONG dung: canh phong van, mat nguoi sat mep, tin buon, canh co nhieu chu tren man hinh.
"""
from __future__ import annotations

import argparse
import random
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

cv2.setNumThreads(2)
W, H, S, FPS = 1920, 1080, 8, 25
VAO, RA = .4, .7        # giay hien dan, mo dan
U, V = 170, 40          # do min luoi ve: doc dai, ngang dai
KEM, VANG = np.float32([222, 250, 255]), np.float32([58, 188, 250])   # BGR


def cong(pts, n):
    """Duong cong muot qua cac diem (Catmull-Rom), chia deu theo do dai."""
    p = np.float32(pts)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    o = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, 60, endpoint=False)[:, None]
        a, b, c, d = p[i - 1:i + 3]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.vstack(o + [p[-2:-1]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(o, axis=0).T))]
    q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, o[:, 0]), np.interp(q, s, o[:, 1])], 1)


def _thu(p):
    """Thu dai goc tren cho gon, khong lan vao giua khung."""
    return [(x * .72 if x > 0 else x, y * .9 if y > 0 else y) for x, y in p]


# moi dai = (mep sang, mep mo, lech pha); [0] goc tren trai, [1] goc duoi phai
_LUA = [
    (_thu([(-60, 520), (0, 465), (140, 345), (372, 282), (558, 228), (744, 146), (905, 20), (990, -60)]),
     _thu([(-60, 520), (0, 462), (105, 352), (225, 235), (330, 105), (405, -5), (450, -70)]), 0.),
    ([(1985, 545), (1920, 604), (1836, 679), (1752, 721), (1566, 763), (1380, 800), (1194, 858), (1000, 1035), (930, 1120)],
     [(1985, 545), (1920, 608), (1842, 700), (1715, 820), (1585, 925), (1515, 1065), (1480, 1130)], 2.1)]
_LUOI = [
    (_thu([(-60, 300), (0, 262), (190, 135), (395, 0), (470, -60)]),
     _thu([(-60, 60), (-20, 30), (40, 0), (80, -30), (120, -70)]), 1.),
    ([(1450, 1125), (1520, 1060), (1700, 935), (1920, 800), (1985, 755)],
     [(1750, 1160), (1790, 1130), (1850, 1095), (1940, 1040), (2000, 1000)], 3.)]
LUA = [(cong(a, U), cong(b, U), h) for a, b, h in _LUA]
LUOI = [(cong(a, 58), cong(b, 58), h) for a, b, h in _LUOI]
_rg = np.random.default_rng(7)
BUI = [(_rg.uniform(0, 700), _rg.uniform(0, 420)) if k % 2 else (_rg.uniform(1150, 1910), _rg.uniform(620, 1070)) for k in range(46)]
BUI_PHA, BUI_CO = _rg.uniform(0, 6.28, 46), _rg.uniform(1.2, 3.4, 46)
_u = np.linspace(0, 1, U)


def kieu(hat: int, goc: str = "ca-hai", guong: bool = False, to: float = 1.) -> dict:
    """Mot bo chuyen dong tu so hat. Cung so -> cung ket qua; hai so lien nhau luon chay nguoc chieu nhau."""
    r = random.Random(hat * 7919 + 13)
    z = {"vong": round(r.uniform(.11, .25), 3) * (1 if hat % 2 else -1),      # vong song moi giay, am = chay nguoc
         "bien": round(r.uniform(.75, 1.5), 2), "xoan": r.choice((0, .25, .4, .6, .75)),
         "cuon": round(r.uniform(.8, 1.7), 2) * (1 if hat // 2 % 2 else -1),  # giay cuon vao, am = cuon tu dau kia
         "pha": round(r.uniform(0, 6.28), 2), "goc": goc, "guong": guong, "to": to}
    return z


def _lac(e, h, p, bien):
    """Mep lua phap phong: song chay doc dai."""
    x = np.linspace(0, 1, len(e))
    g = np.gradient(e, axis=0)
    g /= np.hypot(*g.T)[:, None] + 1e-6
    n = np.stack([-g[:, 1], g[:, 0]], 1)
    return e + n * (bien * np.sin(2 * np.pi * 1.15 * x - p + h) + .45 * bien * np.sin(2 * np.pi * 2.3 * x + p + 2 * h))[:, None]


def khung(j: float, z: dict) -> np.ndarray:
    """Khung thu j (25 hinh/giay) cua kieu z -> BGRA 1920x1080."""
    p = 2 * np.pi * z["vong"] * j / FPS + z["pha"]
    bien, xoan, cuon, to = z["bien"], z["xoan"], z["cuon"], z["to"]
    dung = [z["goc"] != "duoi", z["goc"] != "tren"]   # ve goc tren? ve goc duoi?

    def hien(n):  # cuon dan vao doc theo dai
        x = np.linspace(0, 1, n)
        if cuon < 0:
            x = 1 - x
        r = 1 - (1 - min(1, j / FPS / abs(cuon))) ** 2.2
        return np.clip((r * 1.18 - x) / .16, 0, 1)

    def co(e, k):  # phong quanh goc cua no
        g = np.float32([0, 0] if k == 0 else [W, H])
        return g + (e - g) * to

    A, M, L, D = (np.zeros((H, W), np.float32) for _ in range(4))
    for k, (e1, e2, h) in enumerate(LUA):
        if not dung[k]:
            continue
        rv, a, b = hien(U), _lac(co(e1, k), h, p, 26 * bien), _lac(co(e2, k), h + 1.3, p, 36 * bien)
        if xoan:
            b = a + (b - a) * (1 - xoan * (.5 + .5 * np.sin(2 * np.pi * 1.1 * _u - p + h)))[:, None]
        w = np.hypot(*(b - a).T)
        w /= w.max()
        lan = .5 + .5 * np.sin(2 * np.pi * 1.5 * _u - p + h)
        v = np.linspace(0, 1, V + 1)[:, None, None] ** 1.25
        g = np.round((a[None] * (1 - v) + b[None] * v) * S).astype(np.int32)
        for i in range(V):
            x = ((i + .5) / V) ** 1.25
            mo = np.clip((.20 + .52 * np.exp(-x * 4.2) + .05 * np.sin(x * 9 + _u * 7 - p + h)) * (1 + .9 * (1 - w) ** 2)
                         * (.88 + .24 * lan) + .10 * np.exp(-(1 - x) * 22), 0, .95) * rv
            sang = np.exp(-x * 3.6) * .68 + .25 * (1 - w) ** 2
            for n in range(U - 1):
                q = np.array([g[i, n], g[i, n + 1], g[i + 1, n + 1], g[i + 1, n]])
                cv2.fillConvexPoly(A, q, float(mo[n]), cv2.LINE_8, 3)
                cv2.fillConvexPoly(M, q, float(sang[n]), cv2.LINE_8, 3)
        for n in range(U - 1):
            if rv[n] > .02:
                cv2.line(L, tuple(map(int, a[n] * S)), tuple(map(int, a[n + 1] * S)), float((.55 + .45 * lan[n]) * rv[n]), 4, cv2.LINE_AA, 3)
    A, M = cv2.GaussianBlur(A, (0, 0), 1.1), cv2.GaussianBlur(M, (0, 0), 2)
    for k, (e1, e2, h) in enumerate(LUOI):   # luoi cham
        if not dung[k]:
            continue
        a, b = _lac(co(e1, k), h, p, 20 * bien), _lac(co(e2, k), h + .9, p, 20 * bien)
        for i in range(21):
            x = i / 21
            q = a * (1 - x) + b * x
            mo = (1 - x) ** 1.15 * (.75 + .25 * np.sin(2 * np.pi * 1.2 * np.linspace(0, 1, len(q)) - p + h)) * hien(len(q))
            for (cx, cy), m in zip(q, mo):
                if -5 < cx < W + 5 and -5 < cy < H + 5:
                    cv2.circle(D, (int(cx * S), int(cy * S)), int((3.3 - 1.9 * x) * S), float(m), -1, cv2.LINE_AA, 3)
    for (x, y), f, r in zip(BUI, BUI_PHA, BUI_CO):   # bui sang
        if dung[1 if y > 600 else 0]:
            cv2.circle(L, (int((x + 9 * np.sin(p + f)) * S), int((y + 12 * np.cos(p + f)) * S)), int(r * S),
                       float(.5 + .5 * np.sin(2 * p + f)), -1, cv2.LINE_AA, 3)
    q = cv2.resize(L, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    quang = cv2.resize(cv2.GaussianBlur(q, (0, 0), 2.2) * 1.5 + cv2.GaussianBlur(q, (0, 0), 7) * 1.6, (W, H))
    L = cv2.GaussianBlur(L, (0, 0), .7)
    al = 1 - (1 - np.clip(A, 0, 1)) * (1 - np.clip(quang, 0, .8)) * (1 - np.clip(D * .95, 0, 1)) * (1 - np.clip(L, 0, 1))
    tr = np.clip(M * A / (A + .001) * .9 + L + D * .75 + quang * .35, 0, 1)[..., None]
    o = np.dstack([VANG * (1 - tr) + KEM * tr, al * 255]).clip(0, 255).astype(np.uint8)
    return o[:, ::-1].copy() if z["guong"] else o


def dan(nen, lop, o=1.):
    """Dan BGRA len anh BGR cung co."""
    a = lop[..., 3:].astype(np.float32) / 255. * o
    return (nen * (1 - a) + lop[..., :3] * a).clip(0, 255).astype(np.uint8)


def do_dam(j, n, fps=FPS):
    """Hien dan dau canh, mo dan cuoi canh."""
    return float(np.clip(min((j + 1) / (VAO * fps), (n - j) / (RA * fps)), 0, 1))


def _doc_anh(p: Path):
    g = cv2.imdecode(np.fromfile(str(p), np.uint8), 1)   # cv2.imread khong doc duoc duong dan co dau tieng Viet
    if g is None:
        raise SystemExit(f"không đọc được ảnh {p}")
    return g


def bang(nen: list[Path], ra: Path, hat: int = 1) -> None:
    """Moi anh nen mot bang 2x2: goc tren / goc tren guong / goc duoi / ca hai goc."""
    hang = []
    for p in nen:
        g, o = cv2.resize(_doc_anh(p), (W, H)), []
        for i, (goc, guong) in enumerate((("tren", False), ("tren", True), ("duoi", False), ("ca-hai", False))):
            x = cv2.resize(dan(g, khung(50, kieu(hat + i, goc, guong))), (800, 450), interpolation=cv2.INTER_AREA)
            cv2.rectangle(x, (0, 410), (500, 450), (0, 0, 0), -1)
            cv2.putText(x, f"{i + 1}: --goc {goc}{' --guong' if guong else ''} --hat {hat + i}", (10, 438), 0, .75, (255, 255, 255), 2, 16)
            o.append(x)
        hang.append(np.vstack([np.hstack(o[:2]), np.hstack(o[2:])]))
    cv2.imencode(".jpg", np.vstack(hang), [1, 90])[1].tofile(str(ra))


def _ghi(ra: Path, w: int, h: int, fps: float, tieng: Path | None = None):
    c = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24" if tieng else "bgra", "-s", f"{w}x{h}", "-r", f"{fps:g}", "-i", "-"]
    if tieng:
        c += ["-i", str(tieng), "-map", "0:v", "-map", "1:a?", "-c:a", "copy", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
              "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "2"]
    else:
        c += ["-c:v", "png"]
    return subprocess.Popen([*c, str(ra)], stdin=subprocess.PIPE)


def _dong(p, ra: Path) -> None:
    p.stdin.close()
    if p.wait():
        raise SystemExit(f"ffmpeg lỗi khi ghi {ra}")


def rieng(giay: float, z: dict, ra: Path) -> int:
    n = round(giay * FPS)
    p = _ghi(ra, W, H, FPS)
    for j in range(n):
        g = khung(j, z)
        g[..., 3] = (g[..., 3] * do_dam(j, n)).astype(np.uint8)
        p.stdin.write(g.tobytes())
    _dong(p, ra)
    return n


def gan(canh: Path, z: dict, ra: Path) -> int:
    """Gan vao canh, giu nguyen so khung, khung hinh va tieng."""
    v = cv2.VideoCapture(str(canh))
    n, w, h, fps = int(v.get(7)), int(v.get(3)), int(v.get(4)), v.get(5) or FPS
    if not n or abs(w / h - 16 / 9) > .02:
        raise SystemExit(f"{canh}: không đọc được hoặc không phải khung 16:9 ({w}x{h})")
    p, j = _ghi(ra, w, h, fps, canh), 0
    while True:
        ok, g = v.read()
        if not ok:
            break
        lop = khung(j / fps * FPS, z)
        if (w, h) != (W, H):
            lop = cv2.resize(lop, (w, h), interpolation=cv2.INTER_AREA)
        p.stdin.write(dan(g, lop, do_dam(j, n, fps)).tobytes())
        j += 1
    _dong(p, ra)
    return j


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    v = ap.add_mutually_exclusive_group(required=True)
    v.add_argument("--bang", nargs="+", type=Path, metavar="ANH")
    v.add_argument("--gan", type=Path, metavar="CANH.mp4")
    v.add_argument("--giay", type=float)
    ap.add_argument("--ra", type=Path, required=True)
    ap.add_argument("--goc", choices=("ca-hai", "tren", "duoi"), default="ca-hai")
    ap.add_argument("--guong", action="store_true")
    ap.add_argument("--hat", type=int, default=1)
    ap.add_argument("--to", type=float, default=1., help="cỡ dải lụa, 0.8 tới 1.2")
    ap.add_argument("--xem", action="store_true")
    a = ap.parse_args(argv)
    if a.gan and a.ra.resolve() == a.gan.resolve():
        ap.error("--ra trùng file vào: không ghi đè cảnh gốc")
    if a.giay is not None and not .5 <= a.giay <= 60:
        ap.error("--giay từ 0.5 đến 60")
    z = kieu(a.hat, a.goc, a.guong, a.to)
    if a.xem:
        print("chạy thử, chưa ghi gì:", a.ra, z)
        return 0
    a.ra.parent.mkdir(parents=True, exist_ok=True)
    if a.bang:
        bang(a.bang, a.ra, a.hat)
        print("bảng 4 kiểu:", a.ra)
    else:
        print("xong", a.ra, gan(a.gan, z, a.ra) if a.gan else rieng(a.giay, z, a.ra), "khung")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
