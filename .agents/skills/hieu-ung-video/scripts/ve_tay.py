#!/usr/bin/env python3
"""Ve tay tu anh (kieu whiteboard): but di net muc truoc, to mau sau, tung vung theo dung luc loi doc nhac toi.
Vung chua toi luot luon trong. Chay bang numpy + OpenCV + ffmpeg, khong can trinh duyet.

    python ve_tay.py anh.jpg --ra ra.mp4 --xem                         # in ke hoach, khong ghi gi
    python ve_tay.py anh.jpg --so-do so-do.png                         # anh co luoi toa do de ghi vung.json
    python ve_tay.py anh.jpg --ra ra.mp4 --vung vung.json --chup 3.0   # chup mot khung (ra.png) de soi
    python ve_tay.py anh.jpg --ra ra.mp4 --vung vung.json --giong loi.wav --khung 9:16

vung.json (toa do pixel cua anh goc, thoi gian giay tinh tu dau video):
  {"vung": [{"ten": "cau be", "x": 180, "y": 405, "w": 285, "h": 465, "bat_dau": 5.0, "dai": 4.8,
             "che": [[x, y, w, h]]}]}
  - moi diem anh thuoc vung DAU TIEN phu no; vung tru di vung sau no va cac o "che" cua chinh no.
  - vung ve lan luot, khong chong thoi gian. 2/3 thoi gian ve net muc, 1/3 to mau.
  - khong co vung.json: ca anh mot vung, ve trong --giay tru 1 s.
Diem anh khong vung nao phu chi hien o khung cuoi (giu >= 0,8 s anh day du) — --xem bao ti le nay.

Hoc tu Cuongyd196/whiteboard-video va geeklee/srt-whiteboard-animation (MIT): mat na vung, chia 2:1, duong but
theo o, mep to mau gon song. Viet lai: giu ti le anh, but ve bang hinh khoi tu dung, ma hoa mot lan (ong ffmpeg).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS = 30
O = 10                         # canh o luoi duong but (px khung ra)
MUC = np.array([34, 34, 38], np.uint8)
GIAY_MAC_DINH = (246, 241, 227)
GIU_CUOI = 0.8
KHUNG = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}
_KHUNG_SO = re.compile(r"^(\d{2,4})x(\d{2,4})$")


# ---------- net muc va duong but ----------
def ban_do_muc(rgb: np.ndarray) -> np.ndarray:
    """Diem toi cuc bo = muc (net ve, chu, vien)."""
    xam = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    return cv2.adaptiveThreshold(xam, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 15, 10) == 0


def o_co_muc(muc: np.ndarray, o: int) -> np.ndarray:
    h, w = muc.shape
    hh, ww = -(-h // o), -(-w // o)
    pad = np.zeros((hh * o, ww * o), bool)
    pad[:h, :w] = muc
    return pad.reshape(hh, o, ww, o).any(axis=(1, 3))


_HUONG = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def duong_but(muc: np.ndarray, o: int) -> list[tuple[int, int]]:
    """Thu tu o but di qua: nhom lien thong lon nhat truoc; trong nhom di o ke co nhieu o chua di nhat, it doi huong
    nhat; het o ke thi nhay toi o chua di gan nhat. Moi o dung mot lan. Tat dinh."""
    luoi = o_co_muc(muc, o)
    if not luoi.any():
        return []
    n, nhan = cv2.connectedComponents(luoi.astype(np.uint8), connectivity=8)
    nhom = []
    for k in range(1, n):
        rr, cc = np.nonzero(nhan == k)
        nhom.append(list(zip(rr.tolist(), cc.tolist())))
    nhom.sort(key=lambda g: (-len(g), g[0]))
    con = luoi.copy()                       # o chua di
    dem = cv2.filter2D(luoi.astype(np.float32), -1, np.ones((5, 5), np.float32), borderType=cv2.BORDER_CONSTANT)
    H, W = luoi.shape
    ra: list[tuple[int, int]] = []

    def ke(r, c):
        return [(r + dr, c + dc) for dr, dc in _HUONG if 0 <= r + dr < H and 0 <= c + dc < W and con[r + dr, c + dc]]

    def gan_nhat(r, c, trong):
        tot, kc = None, None
        for (rr, cc) in trong:
            if con[rr, cc]:
                d = (rr - r) ** 2 + (cc - c) ** 2
                if kc is None or d < kc:
                    tot, kc = (rr, cc), d
        return tot

    for g in nhom:
        if ra:
            bat = gan_nhat(*ra[-1], g)
        else:
            bat = max(g, key=lambda p: (dem[p], -p[0], -p[1]))
        con_lai = [p for p in g]
        cur, huong = bat, (0, 0)
        while cur is not None:
            r, c = cur
            con[r, c] = False
            ra.append(cur)
            cac = ke(r, c)
            if cac:
                def diem(p):
                    d = (p[0] - r, p[1] - c)
                    return (-len(ke(*p)), -(d[0] * huong[0] + d[1] * huong[1]), p)
                nxt = min(cac, key=diem)
                huong = (nxt[0] - r, nxt[1] - c)
                cur = nxt
            else:
                con_lai = [p for p in con_lai if con[p]]
                cur = gan_nhat(r, c, con_lai) if con_lai else None
                huong = (0, 0)
    return ra


# ---------- vung ----------
def _so(v, ten):
    if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v):
        raise ValueError(f"{ten} phai la so, dang la {v!r}")
    return float(v)


def kiem_vung(spec, co_anh: tuple[int, int], giay: float = 6.0) -> list[dict]:
    W, H = co_anh
    if spec is None:
        return [{"ten": "ca anh", "x": 0, "y": 0, "w": W, "h": H, "bat_dau": 0.0,
                 "dai": round(max(0.5, giay - 1.0), 3), "che": []}]
    ds = spec.get("vung") if isinstance(spec, dict) else None
    if not isinstance(ds, list) or not ds:
        raise ValueError("vung.json can danh sach 'vung' khong rong")
    ra = []
    for i, v in enumerate(ds, 1):
        if not isinstance(v, dict):
            raise ValueError(f"vung {i} phai la object")
        x, y, w, h = (int(_so(v.get(k), f"vung {i}.{k}")) for k in ("x", "y", "w", "h"))
        if w <= 0 or h <= 0 or x < 0 or y < 0 or x + w > W or y + h > H:
            raise ValueError(f"vung {i} ({x},{y},{w},{h}) nam ngoai anh {W}x{H}")
        bd, dai = _so(v.get("bat_dau"), f"vung {i}.bat_dau"), _so(v.get("dai"), f"vung {i}.dai")
        if bd < 0 or dai <= 0:
            raise ValueError(f"vung {i}: bat_dau >= 0 va dai > 0")
        che = []
        for j, c in enumerate(v.get("che") or [], 1):
            if not (isinstance(c, list) and len(c) == 4):
                raise ValueError(f"vung {i}.che {j} phai la [x, y, w, h]")
            che.append([int(_so(t, f"vung {i}.che {j}")) for t in c])
        ra.append({"ten": str(v.get("ten", f"vung {i}")), "x": x, "y": y, "w": w, "h": h,
                   "bat_dau": bd, "dai": dai, "che": che})
    ra.sort(key=lambda v: v["bat_dau"])
    for a, b in zip(ra, ra[1:]):
        if b["bat_dau"] < a["bat_dau"] + a["dai"] - 1e-6:
            raise ValueError(f"'{b['ten']}' bat dau ({b['bat_dau']}) truoc khi '{a['ten']}' ve xong "
                             f"({a['bat_dau'] + a['dai']:.2f})")
    return ra


def mat_na(vung, hw, doi, s) -> list[np.ndarray]:
    """Mat na tung vung tren khung anh (hw): hinh chu nhat - che - vung sau - phan vung truoc da nhan."""
    h, w = hw

    def hcn(x, y, ww, hh):
        m = np.zeros((h, w), bool)
        x0, y0 = doi(x, y)
        x1, y1 = doi(x + ww, y + hh)
        m[max(0, round(y0)):min(h, round(y1)), max(0, round(x0)):min(w, round(x1))] = True
        return m

    hop = [hcn(v["x"], v["y"], v["w"], v["h"]) for v in vung]
    ra, da = [], np.zeros((h, w), bool)
    for i, v in enumerate(vung):
        m = hop[i] & ~da
        for j in range(i + 1, len(vung)):
            m &= ~hop[j]
        for c in v["che"]:
            m &= ~hcn(*c)
        ra.append(m)
        da |= m
    return ra


def dat_anh(co_anh, khung) -> tuple[tuple[int, int], tuple[int, int, float]]:
    """Dat anh vua khung, giu ti le. Tra ((rong, cao) anh trong khung, (lech x, lech y, ti le))."""
    (aw, ah), (kw, kh) = co_anh, khung
    s = min(kw / aw, kh / ah)
    w, h = min(kw, round(aw * s)), min(kh, round(ah * s))
    return (w, h), ((kw - w) // 2, (kh - h) // 2, s)


# ---------- but ----------
def ve_but(cao_khung: int) -> tuple[np.ndarray, tuple[int, int]]:
    """But da tu ve (RGBA) + vi tri dau ngoi. But nghieng 35 do, dau ngoi o goc duoi trai."""
    L = max(60, round(cao_khung * 0.26))
    k = 3
    S = int(L * 1.05) + 40
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    g = math.radians(35)
    u = (math.sin(g), -math.cos(g))
    v = (math.cos(g), math.sin(g))
    tip = (24 * k, (S - 24) * k)
    r = L * 0.075 * k

    def p(a, b):
        return (tip[0] + u[0] * a * k * L / L + v[0] * b, tip[1] + u[1] * a * k * L / L + v[1] * b)

    Lk = L
    d.polygon([p(0, 0), p(Lk * 0.12, -r * 0.55), p(Lk * 0.12, r * 0.55)], fill=(30, 30, 34, 255))
    d.polygon([p(Lk * 0.12, -r * 0.55), p(Lk * 0.2, -r), p(Lk * 0.2, r), p(Lk * 0.12, r * 0.55)],
              fill=(215, 205, 190, 255))
    d.polygon([p(Lk * 0.2, -r), p(Lk * 0.78, -r), p(Lk * 0.78, r), p(Lk * 0.2, r)], fill=(40, 96, 210, 255))
    d.polygon([p(Lk * 0.2, -r), p(Lk * 0.78, -r), p(Lk * 0.78, -r * 0.35), p(Lk * 0.2, -r * 0.35)],
              fill=(90, 140, 235, 255))
    d.polygon([p(Lk * 0.78, -r * 1.05), p(Lk, -r * 1.05), p(Lk, r * 1.05), p(Lk * 0.78, r * 1.05)],
              fill=(25, 60, 150, 255))
    bong = Image.new("RGBA", im.size, (0, 0, 0, 0))
    bong.paste((0, 0, 0, 70), (int(8 * k), int(10 * k)), im.getchannel("A"))
    bong = bong.filter(ImageFilter.GaussianBlur(6 * k))
    goc = Image.alpha_composite(bong, im).resize((S, S), Image.LANCZOS)
    return np.asarray(goc).copy(), (24, S - 24)


def dan_but(fr: np.ndarray, but, dau, xy):
    anh, (tx, ty) = but, dau
    h, w = anh.shape[:2]
    x0, y0 = round(xy[0]) - tx, round(xy[1]) - ty
    H, W = fr.shape[:2]
    a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if a0 >= a1 or b0 >= b1:
        return
    m = anh[b0 - y0:b1 - y0, a0 - x0:a1 - x0]
    al = m[..., 3:4].astype(np.float32) / 255
    vung = fr[b0:b1, a0:a1].astype(np.float32)
    fr[b0:b1, a0:a1] = (vung * (1 - al) + m[..., :3] * al).astype(np.uint8)


# ---------- dung khung ----------
def _mau_giay(rgb: np.ndarray) -> tuple[int, int, int]:
    h, w = rgb.shape[:2]
    m = max(3, min(h, w) // 50)
    goc = np.concatenate([rgb[:m, :m].reshape(-1, 3), rgb[:m, -m:].reshape(-1, 3),
                          rgb[-m:, :m].reshape(-1, 3), rgb[-m:, -m:].reshape(-1, 3)])
    med = np.median(goc, axis=0)
    return tuple(int(x) for x in med) if med.mean() > 200 else GIAY_MAC_DINH


def _e_sin(p):
    return 0.5 - 0.5 * math.cos(math.pi * p)


class Ve:
    def __init__(self, anh: Path, vung: list[dict], khung: tuple[int, int], fps: int = FPS,
                 giay: float = 0.0, o: int = O):
        goc = np.asarray(Image.open(anh).convert("RGB"))
        self.co_anh = (goc.shape[1], goc.shape[0])
        self.khung, self.fps, self.o, self.vung = khung, fps, o, vung
        (w, h), (ox, oy, s) = dat_anh(self.co_anh, khung)
        nho = cv2.resize(goc, (w, h), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        giay_mau = _mau_giay(goc)
        self.giay_nen = np.array(giay_mau, np.uint8)
        self.mau = np.empty((khung[1], khung[0], 3), np.uint8)
        self.mau[:] = self.giay_nen
        self.mau[oy:oy + h, ox:ox + w] = nho
        self.muc = np.zeros(self.mau.shape[:2], bool)
        self.muc[oy:oy + h, ox:ox + w] = ban_do_muc(nho)

        def doi(x, y):
            return ox + x * s, oy + y * s

        self.mat = mat_na(vung, self.mau.shape[:2], doi, s)
        self.duong = [duong_but(self.muc & m, o) for m in self.mat]
        cuoi = max(v["bat_dau"] + v["dai"] for v in vung)
        self.tong = round(max(giay, cuoi + GIU_CUOI), 3)
        # chi tinh diem co hinh (khac mau giay ro) — nen giay trong khong vung nao ve cung khong sao
        co_hinh = np.abs(self.mau.astype(np.int16) - self.giay_nen.astype(np.int16)).sum(axis=-1) > 30
        tong_phu = np.logical_or.reduce(self.mat) if self.mat else np.zeros_like(co_hinh)
        self.chua_phu = float((co_hinh & ~tong_phu).sum()) / max(1, co_hinh.sum())

    def cac_khung(self, but: bool = True):
        """Sinh (chi so, khung RGB) theo thu tu. Khung tra ve dung lai bo dem — sao chep neu can giu."""
        n = round(self.tong * self.fps)
        canvas = np.empty_like(self.mau)
        canvas[:] = self.giay_nen
        bh = ve_but(self.khung[1]) if but else None
        o = self.o
        lich = []
        for v, m, d in zip(self.vung, self.mat, self.duong):
            a = round(v["bat_dau"] * self.fps)
            tong = max(1, round(v["dai"] * self.fps))
            n_net = round(tong * 2 / 3) if d else 0
            lich.append((a, n_net, tong, v, m, d))
        k_vung, da_net = 0, 0
        xong_mau = [False] * len(lich)
        but_xy = None
        het = max(a + t for a, _, t, *_ in lich)
        for k in range(n):
            for i, (a, n_net, tong, v, m, d) in enumerate(lich):
                if k < a or xong_mau[i]:
                    continue
                j = k - a
                if j < n_net:
                    if i != k_vung:
                        k_vung, da_net = i, 0
                    toi = math.ceil(len(d) * (j + 1) / n_net)
                    for (r, c) in d[da_net:toi]:
                        sl = (slice(r * o, (r + 1) * o), slice(c * o, (c + 1) * o))
                        chon = self.muc[sl] & m[sl]
                        canvas[sl][chon] = MUC
                    da_net = toi
                    r, c = d[toi - 1]
                    but_xy = (c * o + o / 2, r * o + o / 2)
                elif j < tong:
                    p = _e_sin((j - n_net + 1) / (tong - n_net))
                    but_xy = self._to_mau(canvas, m, p, j - n_net, tong - n_net)
                else:
                    canvas[m] = self.mau[m]
                    xong_mau[i] = True
                    but_xy = None
                break
            if k >= het:
                canvas[:] = self.mau
                but_xy = None
            if bh is not None and but_xy is not None:
                fr = canvas.copy()
                dan_but(fr, bh[0], bh[1], but_xy)
                yield k, fr
            else:
                yield k, canvas

    def _to_mau(self, canvas, m, p, j, n):
        ys, xs = np.nonzero(m.any(axis=1))[0], np.nonzero(m.any(axis=0))[0]
        if not len(ys):
            return None
        y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
        h, w = y1 - y0, x1 - x0
        bien = float(np.clip(0.04 * h, 12, 52))
        x = np.arange(w, dtype=np.float32)
        song = bien * 0.5 * (np.sin(x / max(24, w / 20)) + 0.35 * np.sin(x / max(8, w / 72) + 1.7))
        dau = -bien + p * (h + 2 * bien)
        yy = np.arange(h, dtype=np.float32)[:, None]
        lo = (yy <= dau + song[None, :]) & m[y0:y1, x0:x1]
        canvas[y0:y1, x0:x1][lo] = self.mau[y0:y1, x0:x1][lo]
        luot = 12
        f = (j + 1) / max(1, n) * luot
        q = f - int(f)
        bx = q if int(f) % 2 == 0 else 1 - q
        cx = int(min(w - 1, bx * (w - 1)))
        return x0 + cx, y0 + float(np.clip(dau + song[cx], 0, h - 1))


# ---------- lenh ----------
def doc_khung(s: str) -> tuple[int, int]:
    if s in KHUNG:
        return KHUNG[s]
    m = _KHUNG_SO.match(s)
    if not m or int(m[1]) % 2 or int(m[2]) % 2:
        raise ValueError(f"--khung nhan 16:9, 9:16, 1:1 hoac RONGxCAO (so chan), dang la {s!r}")
    return int(m[1]), int(m[2])


def do_dai(p: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                          "default=nw=1:nk=1", str(p)], capture_output=True, text=True)
    try:
        return float(out.stdout.strip())
    except ValueError:
        raise ValueError(f"khong doc duoc do dai {p}") from None


def so_do(anh: Path, ra: Path, vung: list[dict] | None):
    im = Image.open(anh).convert("RGB")
    d = ImageDraw.Draw(im)
    W, H = im.size
    buoc = 100 if max(W, H) <= 2000 else 200
    f = ImageFont.load_default(size=max(12, min(W, H) // 60))
    for x in range(0, W, buoc):
        d.line([(x, 0), (x, H)], fill=(255, 0, 140), width=1)
        d.text((x + 3, 3), str(x), font=f, fill=(255, 0, 140))
    for y in range(0, H, buoc):
        d.line([(0, y), (W, y)], fill=(255, 0, 140), width=1)
        d.text((3, y + 3), str(y), font=f, fill=(255, 0, 140))
    for i, v in enumerate(vung or [], 1):
        d.rectangle([v["x"], v["y"], v["x"] + v["w"], v["y"] + v["h"]], outline=(0, 160, 255), width=4)
        d.text((v["x"] + 6, v["y"] + 6), f"{i}. {v['ten']}", font=f, fill=(0, 120, 255))
    im.save(ra)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Ve tay tu anh (whiteboard): net muc truoc, to mau sau, tung vung")
    ap.add_argument("anh", type=Path)
    ap.add_argument("--ra", type=Path)
    ap.add_argument("--vung", type=Path, help="vung.json; bo trong = ca anh mot vung")
    ap.add_argument("--giay", type=float, default=6.0, help="do dai khi khong co vung.json (mac dinh 6)")
    ap.add_argument("--khung", default="16:9", help="16:9 | 9:16 | 1:1 | RONGxCAO")
    ap.add_argument("--giong", type=Path, help="file giong doc ghep vao (video dai it nhat bang giong)")
    ap.add_argument("--fps", type=int, default=FPS)
    ap.add_argument("--xem", action="store_true", help="chi in ke hoach, khong ghi gi")
    ap.add_argument("--chup", type=float, help="chup khung tai giay nay ra <ra>.png")
    ap.add_argument("--so-do", type=Path, help="ghi anh co luoi toa do (+ vung) de ghi vung.json")
    a = ap.parse_args(argv)
    try:
        if not a.anh.exists():
            raise ValueError(f"khong thay anh {a.anh}")
        with Image.open(a.anh) as im:
            co = im.size
        spec = json.loads(a.vung.read_text(encoding="utf-8")) if a.vung else None
        vung = kiem_vung(spec, co, a.giay)
        if a.so_do:
            if a.xem:
                print(f"(xem) se ghi so do {a.so_do}")
                return 0
            so_do(a.anh, a.so_do, vung if a.vung else None)
            print(f"Da ghi so do {a.so_do}")
            return 0
        khung = doc_khung(a.khung)
        giay = a.giay if not a.vung else 0.0
        if a.giong:
            if not a.giong.exists():
                raise ValueError(f"khong thay file giong {a.giong}")
            giay = max(giay, do_dai(a.giong))
        ve = Ve(a.anh, vung, khung, a.fps, giay)
        print(f"Anh {co[0]}x{co[1]} -> khung {khung[0]}x{khung[1]} @ {a.fps}, tong {ve.tong:.2f} s")
        print(f"{'#':>2}  {'bat dau':>7}  {'dai':>5}  {'o muc':>6}  ten vung")
        for i, (v, d) in enumerate(zip(vung, ve.duong), 1):
            print(f"{i:>2}  {v['bat_dau']:>7.2f}  {v['dai']:>5.2f}  {len(d):>6}  {v['ten']}")
        if ve.chua_phu > 0.01:
            print(f"Canh bao: {ve.chua_phu:.0%} anh khong thuoc vung nao — chi hien o khung cuoi")
        if a.xem:
            return 0
        if not a.ra:
            raise ValueError("can --ra")
        a.ra.parent.mkdir(parents=True, exist_ok=True)
        if a.chup is not None:
            dich = min(round(ve.tong * a.fps) - 1, max(0, round(a.chup * a.fps)))
            for k, fr in ve.cac_khung():
                if k == dich:
                    Image.fromarray(fr).save(a.ra.with_suffix(".png"))
                    break
            print(f"Da chup khung {a.chup:.2f} s -> {a.ra.with_suffix('.png')}")
            return 0
        if not shutil.which("ffmpeg"):
            raise ValueError("can ffmpeg trong PATH")
        W, H = khung
        t = f"{ve.tong:.3f}"
        lenh = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                "-r", str(a.fps), "-i", "-"]
        if a.giong:
            lenh += ["-i", str(a.giong), "-filter_complex", f"[1:a]aresample=48000,apad=whole_dur={t}[a]",
                     "-map", "0:v", "-map", "[a]"]
        else:   # tieng phai huu han, neu khong ffmpeg quay mai khong doc hinh
            lenh += ["-f", "lavfi", "-t", t, "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a"]
        lenh += ["-t", t, "-c:v", "libx264", "-preset", "faster", "-crf", "20", "-threads", "2",
                 "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(a.ra)]
        p = subprocess.Popen(lenh, stdin=subprocess.PIPE)
        try:
            for _, fr in ve.cac_khung():
                p.stdin.write(fr.tobytes())
        finally:
            p.stdin.close()
        if p.wait():
            raise subprocess.CalledProcessError(p.returncode, "ffmpeg")
        print(f"Da dung {a.ra}")
        return 0
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"LOI: {e}", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as e:
        print(f"LOI ffmpeg: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
