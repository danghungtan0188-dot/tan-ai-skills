"""Dung hinh tung canh tu lich.json -> <du_an>/ra/doan/<id>.mp4 (chi hinh), chay nhe (uu tien thap, 2 luong).

Lay nguyen ban dung.py cua video "Tri an thuong binh" 23/12/2026, bo cac cho viet cung:
thu muc clip, logo, the mo/ket, clip sang them, ten giu lien, so am, mo vao/ra, tat phu de -> doc tu du-an.xlsx.
Moi khung: canh goc (cham/nhanh, zoom muot) -> mau (LUT) -> chu khoa / the / bo chu / banner -> logo -> phu de tung chu.
The thong tin: file .mov (render_mau.py, render_tieu_de.py) dat tren nen mo; hoac the viet rieng trong <du_an>/the_rieng.py.
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import bang, noi_khung

cv2.setNumThreads(1)
W, H = 1920, 1080
THAP = 0x00004000 if sys.platform == "win32" else 0  # BelowNormal
SANG_THEM = "eq=brightness=.025:gamma=1.10:saturation=1.04"
NB = "\u00a0"


def _tim_len(ten: str) -> Path:
    for p in Path(__file__).resolve().parents:
        if (p / ten).exists():
            return p / ten
    raise FileNotFoundError(ten)


class DuAn:
    """Moi thu doc tu lich.json + du-an.xlsx (trang Chung) cua mot du an."""

    def __init__(self, goc: Path):
        self.goc = Path(goc).resolve()
        self.L = json.loads((self.goc / "lich.json").read_text(encoding="utf-8"))
        self.chung = self.L.get("chung", {})
        self.FPS = self.L.get("fps", 25)
        self.DH = self.duong(self.chung.get("do_hoa") or "dh")
        lj = self.DH / "lop" / "lop.json"
        self.LOP = json.loads(lj.read_text()) if lj.exists() else {}
        self.RA = self.goc / "ra" / "doan"
        lut = json.loads(_tim_len("tai-nguyen").joinpath("lut", "cong-thuc.json").read_text(encoding="utf-8"))
        self.MAU = ",".join(lut[k]["f"] for k in (self.chung.get("mau") or "ban-tin+am").split("+") if k)
        self.SANG = set(bang._ds(self.chung.get("clip_sang")))
        self.GOC = tuple(bang._ds(self.chung.get("clip_goc")))  # clip giu mau goc (khong LUT), so khop dau ten
        self.TEN = bang._ds(self.chung.get("ten_giu"))
        self.SO_AM = {}
        for x in bang._ds(self.chung.get("so_am")):
            k, _, v = x.partition("=")
            self.SO_AM[k.strip()] = int(v)
        logo = self.duong(self.chung.get("logo") or "dh/lop/logo-mau.png")
        self.logo_png = logo if logo.exists() else None
        self.the_rieng = None
        tr = self.goc / "the_rieng.py"
        if tr.exists():
            sp = importlib.util.spec_from_file_location("the_rieng", tr)
            self.the_rieng = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(self.the_rieng)

    def duong(self, p) -> Path:
        p = Path(str(p)).expanduser()
        return p if p.is_absolute() else self.goc / p

    def clip(self, ten: str) -> str:
        p = bang.tim_clip(self.chung, self.goc, ten)
        if not p:
            raise FileNotFoundError(f"Không thấy clip {ten} trong thư mục clip")
        return str(p)

    def giong(self, n: int) -> Path:
        return self.duong(self.chung.get("thu_muc_giong") or "media/giong") / f"doan-{n:02d}.wav"


DA: DuAn = None  # type: ignore


def nap(goc) -> DuAn:
    global DA, LOGO, _anh, _sil, _pdc, NEN_NAVY, KL_MO, LOGO_M
    DA = DuAn(goc)
    _anh, _sil, _pdc = {}, {}, {}
    NEN_NAVY = KL_MO = None
    LOGO = LOGO_M = None
    if DA.logo_png:
        im = Image.open(DA.logo_png).convert("RGBA")
        lg = np.array(im.resize((LG_W, round(im.height * LG_W / im.width)), Image.LANCZOS)).astype(np.float32)
        LOGO = (lg[..., 2::-1].copy(), lg[..., 3:] / 255.0)
        lm = np.array(im).astype(np.float32)
        LOGO_M = (lm[..., 2::-1].copy(), lm[..., 3:] / 255.0)
    return DA


# ---------- tien ich ----------
def ease(x):  # in-out sine
    x = min(1, max(0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)


def ra_(x):   # out cubic
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3


def bat(x, s=1.7):  # back-out (bat nay)
    x = min(1, max(0, x)); x -= 1; return x * x * ((s + 1) * x + s) + 1


def doan(t, a, b):
    return (t - a) / max(1e-6, b - a)


_anh = {}


def lop(ten):
    if ten not in _anh:
        im = np.array(Image.open(DA.DH / "lop" / f"{ten}.png").convert("RGBA")).astype(np.float32)
        _anh[ten] = (im[..., 2::-1].copy(), im[..., 3:] / 255.0, DA.LOP[ten])
    return _anh[ten]


def dan(f, bgr, a, x, y, alpha=1.0):
    """dan anh bgr (float) co kenh a (0..1) vao khung f (float) tai x,y"""
    if alpha <= 0.003: return
    h, w = bgr.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    s = bgr[y0 - y:y1 - y, x0 - x:x1 - x]; m = a[y0 - y:y1 - y, x0 - x:x1 - x] * alpha
    v = f[y0:y1, x0:x1]; v *= (1 - m); v += s * m


def dat(f, ten, alpha=1.0, dx=0, dy=0, sc=1.0, sx=None):
    """dat lop ten: alpha, dich (dx,dy), phong sc quanh tam lop (sx: chi phong ngang, ve gach)"""
    if alpha <= 0.003: return
    bgr, a, (x, y, w, h) = lop(ten)
    if sc != 1.0 or sx is not None:
        kx, ky = (sx, 1.0) if sx is not None else (sc, sc)
        nw, nh = max(1, int(w * kx)), max(1, int(h * ky))
        bgr = cv2.resize(bgr, (nw, nh), interpolation=cv2.INTER_LINEAR); a = cv2.resize(a, (nw, nh))[..., None]
        x += (w - nw) / 2 if sx is None else 0; y += (h - nh) / 2; w, h = nw, nh
    dan(f, bgr, a, x + dx, y + dy, alpha)


# ---------- doc canh goc ----------
def loc(clip, extra=""):
    if DA.GOC and clip.startswith(DA.GOC):
        return extra or "null"
    f = DA.MAU + ("," + SANG_THEM if clip in DA.SANG else "")
    return f + ("," + extra if extra else "")


_fps = {}


def fps_goc(clip) -> float:
    f = DA.clip(clip)
    if f not in _fps:
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
                            "-of", "default=nw=1:nk=1", f], capture_output=True, text=True).stdout.strip()
        a, _, b = (o.splitlines() or ["0"])[0].partition("/")
        _fps[f] = float(a or 0) / float(b or 1) if float(b or 1) else 0.0
    return _fps[f]


def doc_clip(clip, vao, toc, n, extra=""):
    """n khung tu clip, toc do toc (0.6 = cham 0.6x), da chinh mau. Lam cham thieu khung thi them khung moi (noi_khung)."""
    fg = fps_goc(clip) if toc < 1 else 0
    if fg and noi_khung.can_noi(fg, toc, DA.FPS):
        k = math.ceil(n * fg * toc / DA.FPS) + 2
        nguon = _khung_clip(clip, vao, f"fps={fg:.5f}", k, extra)
        try:
            yield from noi_khung.noi(nguon, fg, toc, DA.FPS, n)
        finally:
            nguon.close()  # dung som thi van tat ffmpeg ngay
        return
    yield from _khung_clip(clip, vao, f"setpts=(PTS-STARTPTS)/{toc},fps={DA.FPS},tpad=stop_mode=clone:stop_duration=30", n, extra)


def _khung_clip(clip, vao, nhip, n, extra=""):
    cmd = ["ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{vao:.3f}", "-i", DA.clip(clip), "-an",
           "-vf", f"{nhip},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{loc(clip, extra)}",
           "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=THAP)  # dong som -> ffmpeg keu "broken pipe", vo hai
    try:
        for _ in range(n):
            b = p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    finally:
        p.stdout.close(); p.wait()


def doc_anh(clip, t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", DA.clip(clip), "-frames:v", "1",
                        "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{loc(clip)}",
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, creationflags=THAP).stdout
    return np.frombuffer(b, np.uint8).reshape(H, W, 3)


def zoom(img, z, cx, cy):
    """phong z quanh diem (cx,cy) ti le, giu khung luon kin"""
    if abs(z - 1) < 1e-4: return img
    tx = min(0, max(W * (1 - z), W / 2 - z * W * cx)); ty = min(0, max(H * (1 - z), H / 2 - z * H * cy))
    M = np.float32([[z, 0, tx], [0, z, ty]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def chia_khung(cs, n, fps):
    """So khung cua tung canh nho trong mot muc dai n khung."""
    # canh co "ra" (phan tu thu 8): so khung co dinh = (ra - vao) / toc; cac canh con lai chia deu phan con lai
    co_dinh = {i: max(1, round((c[7] - c[1]) / c[2] * fps)) for i, c in enumerate(cs) if c[0] not in ("anh", "the") and len(c) > 7}
    con = n - sum(co_dinh.values()); tu_do = [i for i in range(len(cs)) if i not in co_dinh]; k = max(1, len(tu_do))
    if con < 0 or (con > 0 and not tu_do):  # khong du cho: quay ve chia deu
        co_dinh = {}; con = n; tu_do = list(range(len(cs))); k = len(cs)
    return [co_dinh[i] if i in co_dinh else con // k + (1 if tu_do.index(i) < con % k else 0) for i in range(len(cs))]


def nguon_canh(m, n):
    """khung goc (uint8) cho muc v/h: noi cac canh, chia deu thoi luong, zoom muot"""
    for c, nn in zip(m["canh"], chia_khung(m["canh"], n, DA.FPS)):
        if c[0] == "the":  # ("the", tep.mov, clip nen, vao): the do hoa tren nen mo, chen giua cac canh
            the = doc_mov(DA.duong(c[1]), nn)
            for i, g in enumerate(doc_clip(c[2], c[3], 1.0, nn)):
                f = nen_the(g, i / DA.FPS); fr = next(the, None)
                if fr is not None: dan_mov(f, fr)
                yield np.clip(f, 0, 255).astype(np.uint8)
        elif c[0] == "anh":
            _, clip, t, z0, z1, cx, cy = c; g = doc_anh(clip, t)
            for i in range(nn):
                yield zoom(g, z0 + (z1 - z0) * ease(i / max(1, nn - 1)), cx, cy)
        else:
            clip, vao, toc, z0, z1, cx, cy = c[:7]
            for i, g in enumerate(doc_clip(clip, vao, toc, nn)):
                yield zoom(g, z0 + (z1 - z0) * ease(i / max(1, nn - 1)), cx, cy)


# ---------- logo: goc tren phai, cach mep 5% (EBU R95) ----------
LG_W = 230
LOGO = LOGO_M = None

# ---------- phu de hien tung chu ----------
_FONT_PD = "C:/Windows/Fonts/seguisb.ttf"  # Segoe UI Semibold, co du dau tieng Viet
FB = ImageFont.truetype(_FONT_PD, 36) if os.path.exists(_FONT_PD) else ImageFont.load_default(36)


def giu_ten(s):
    for t in DA.TEN: s = s.replace(t, t.replace(" ", NB))
    return s


def chia_dong(s, toi=58):
    ve = [v.strip() for v in re.split(r"(?<=,)\s+", s) if v.strip()]
    ra, cur = [], ""
    for v in ve:
        parts = [v]
        if len(v) > toi:
            t = v.split(" "); n = -(-len(v) // toi); per = -(-len(t) // n)
            parts = [" ".join(t[i:i + per]) for i in range(0, len(t), per)]
        for w in parts:
            if cur and len(cur) + 1 + len(w) > toi: ra.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
    if cur: ra.append(cur)
    return ra


_sil = {}


def khoang_noi(n):
    """(bat dau, ket thuc) tieng noi trong file giong, do bang silencedetect"""
    if n not in _sil:
        p = str(DA.giong(n))
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
        o = subprocess.run(["ffmpeg", "-v", "info", "-i", p, "-af", "silencedetect=n=-40dB:d=0.12", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", o)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", o)]
        a = en[0] if st and st[0] < 0.05 and en else 0.0
        b = st[-1] if st and st[-1] > d - 1.0 else d
        _sil[n] = (a, b)
    return _sil[n]


def moc_chu(n):
    """[(dong, [(chu, t_bat_dau)])] cho cau n; trong so theo so am tieng + nghi o dau phay"""
    s = giu_ten(DA.L["pd"][str(n)]); a, b = khoang_noi(n)
    dong = chia_dong(s); tu = [w for d in dong for w in d.split(" ")]
    tr = []
    for w in tu:
        k = DA.SO_AM.get(w, 0 if w in ("–", "-") else len(w.split(NB)))
        tr.append(k + (0.9 if w.endswith((",", ".")) else 0))
    tong = sum(tr); t, i, ra = a, 0, []
    for d in dong:
        ds = []
        for w in d.split(" "):
            ds.append((w, t)); t += (b - a) * tr[i] / tong; i += 1
        ra.append((d, ds))
    return ra, b


_pdc = {}


def anh_pd(d, k):
    """anh dong phu de, k chu dau da doc (trang), chu dang doc vang, con lai trang mo"""
    key = (d, k)
    if key in _pdc: return _pdc[key]
    ws = d.split(" "); sp = FB.getlength(" ")
    wl = [FB.getlength(w) for w in ws]; tw = sum(wl) + sp * (len(ws) - 1)
    pw, ph = int(tw + 56), 62
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, pw - 1, ph - 1), 14, fill=(14, 4, 6, 165))
    x = 28
    for i, (w, l) in enumerate(zip(ws, wl)):
        c = (255, 255, 255, 255) if i < k else (255, 214, 90, 255) if i == k else (255, 255, 255, 120)
        dr.text((x + 1, 10), w, font=FB, fill=(0, 0, 0, 150 if i <= k else 60)); dr.text((x, 8), w, font=FB, fill=c); x += l + sp
    a = np.array(im).astype(np.float32)
    _pdc[key] = (a[..., 2::-1].copy(), a[..., 3:] / 255.0)
    return _pdc[key]


def ve_pd(f, m, t):
    if m.get("tat_pd"): return
    for g in m.get("giong", []):
        n = g["cau"]
        ds, b = moc_chu(n); t0 = g["t"]; tt = t - t0
        if tt < -0.05 or tt > b + 0.25: continue
        for j, (d, ws) in enumerate(ds):
            dau = ws[0][1]; cuoi = ds[j + 1][1][0][1] - 0.08 if j + 1 < len(ds) else b + 0.25
            if dau - 0.08 <= tt < cuoi:
                k = sum(1 for _, s in ws if s <= tt) - 1
                bgr, a = anh_pd(d, max(0, k))
                al = min(1, (tt - dau + 0.08) / 0.12)
                dan(f, bgr, a, (W - bgr.shape[1]) / 2, H - 34 - bgr.shape[0], al)


# ---------- chu khoa (ba lop, ve san bang do_hoa.py) ----------
def ve_khoa(f, m, t, D, hook=False):
    i = m["id"]; a0 = 0.08 if hook else float(m.get("khoa_tu") or 0.25); vx, vy = m.get("vi", (0, 0)); ket = D - (0.12 if hook else 0.3)
    if not hook: ket = min(ket, a0 + float(m.get("khoa_giay") or 5.2))  # khoa_giay: chu khoa tat som (vd truoc cu cat sang canh co mat nguoi)
    ra_a = 1 - ease(doan(t, ket - 0.25, ket))
    if t < a0 or ra_a <= 0: return
    if f"k_{i}_chu" not in DA.LOP: return  # chua ve chu khoa: chay do-hoa
    if f"k_{i}_tay" in DA.LOP:
        x = ra_(doan(t, a0, a0 + 0.4)); dat(f, f"k_{i}_tay", x * ra_a, dx=vx - 60 * (1 - x), dy=vy)
    x = doan(t, a0 + 0.12, a0 + 0.5); dat(f, f"k_{i}_chu", min(1, x * 3) * ra_a, dx=vx, dy=vy, sc=1.35 - 0.35 * bat(x) if x < 1 else 1.0)
    if f"k_{i}_vien" in DA.LOP:
        x = ra_(doan(t, a0 + 0.45, a0 + 0.8)); dat(f, f"k_{i}_vien", x * ra_a, dx=vx, dy=vy + 40 * (1 - x))


# ---------- lop dong (.mov nen trong suot: bo chu, banner, the) ----------
def doc_mov(p, n):
    cmd = ["ffmpeg", "-v", "error", "-threads", "1", "-i", str(p), "-vf", f"fps={DA.FPS},scale={W}:{H}", "-frames:v", str(n),
           "-f", "rawvideo", "-pix_fmt", "bgra", "-"]
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=THAP)
    while True:
        b = pr.stdout.read(W * H * 4)
        if len(b) < W * H * 4: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 4)
    pr.wait()


def dan_mov(f, fr, dy=0, dx=0):
    """dan khung bgra fr vao f, dich (dx, dy), chi xu ly vung co hinh"""
    ys, xs = np.nonzero(fr[::8, ::8, 3])
    if len(ys) == 0: return
    y0, y1 = max(0, ys.min() * 8 - 8), min(H, ys.max() * 8 + 16)
    x0, x1 = max(0, xs.min() * 8 - 8), min(W, xs.max() * 8 + 16)
    ty0, ty1 = max(0, y0 + dy), min(H, y1 + dy); tx0, tx1 = max(0, x0 + dx), min(W, x1 + dx)
    if ty1 <= ty0 or tx1 <= tx0: return
    s = fr[ty0 - dy:ty1 - dy, tx0 - dx:tx1 - dx]
    m = s[..., 3:].astype(np.float32) / 255.0
    v = f[ty0:ty1, tx0:tx1]; v *= (1 - m); v += s[..., :3].astype(np.float32) * m


def tep_bo_chu(m) -> Path:
    kieu, _, chu = m["bochu"].partition("|")
    return DA.DH / "bo-chu" / (f"chu-{m['id']}.mov" if chu else f"chu-{kieu.strip()}.mov")


def tep_banner(m) -> Path:
    return DA.DH / "banner" / f"{m.get('ban_tep') or m['id']}.mov"


# ---------- nen the thong tin ----------
HAT = np.random.default_rng(7).random((70, 4))  # x, y, toc do, co


def nen_the(g, t):
    s = cv2.resize(g, (480, 270), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), 6)
    s = cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
    toi = np.array([22, 8, 52], np.float32)
    s = s * 0.34 + toi * 0.66
    yy, xx = np.ogrid[:H, :W]
    vg = 1 - 0.55 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    s *= np.clip(vg, 0.35, 1)[..., None]
    for x, y, v, c in HAT:  # hat sang vang troi len
        py = (y * H - t * (20 + 40 * v)) % H; px = x * W + 12 * math.sin(t * 0.8 + y * 9)
        r = 1.5 + 3 * c; al = 0.25 + 0.5 * (0.5 + 0.5 * math.sin(t * 2 + x * 20))
        cv2.circle(s, (int(px), int(py)), int(r), (70 + 50 * al, 150 + 60 * al, 200 + 55 * al), -1, cv2.LINE_AA)
    return s


def ve_the(f, m, t, D):
    """the viet rieng cho du an (the_rieng.py) -- khong co thi bo qua (the .mov da dan o khung_muc)"""
    if DA.the_rieng is not None and hasattr(DA.the_rieng, "ve_the"):
        DA.the_rieng.ve_the(f, m, t, D, sys.modules[__name__])


# ---------- chop / lech mau o cu cat ----------
def chop(f, i):
    if i < 3: f += (255 - f) * (0.75, 0.4, 0.12)[i]
    if i < 2:
        b = f[..., 0].copy(); r = f[..., 2].copy()
        f[..., 0] = np.roll(b, -10 + 4 * i, axis=1); f[..., 2] = np.roll(r, 10 - 4 * i, axis=1)


# ---------- the mo dau kieu kenh: KetLaser -> nen navy mang cham noi + logo + chu vang ----------
MANG = np.random.default_rng(3).random((46, 4))
_yy, _xx = np.mgrid[:H, :W]
NEN_NAVY = None
MOV_MO = None
KL_MO = None
T_LASER = 3.0  # giay: het doan KetLaser ve logo


def _khung_thu_muc(p: Path) -> list[str]:
    return [str(p / x) for x in sorted(os.listdir(p)) if x.lower().endswith((".png", ".jpg", ".jpeg"))]


def the_mo(t, D):
    global KL_MO
    if KL_MO is None:
        p = DA.duong(DA.chung.get("the_mo") or "dh/kl/mo-laser2")
        KL_MO = _khung_thu_muc(p) if p.is_dir() else []
    if t < T_LASER and KL_MO:
        return cv2.imread(KL_MO[min(int(round(t * DA.FPS)), len(KL_MO) - 1)]).astype(np.float32)
    return the_mo_chu(t - (T_LASER if KL_MO else 0), D - (T_LASER if KL_MO else 0))


def the_mo_chu(t, D):
    global NEN_NAVY
    if NEN_NAVY is None:
        r = np.sqrt(((_xx - W / 2) / W) ** 2 + ((_yy - H * .45) / H) ** 2)
        k = np.clip(r / 0.75, 0, 1)[..., None]
        NEN_NAVY = (np.array([150, 60, 12], np.float32) * (1 - k) + np.array([48, 12, 2], np.float32) * k)
    f = NEN_NAVY.copy()
    P = [(x * W + 40 * math.sin(t * .5 + v * 7), y * H + 30 * math.cos(t * .4 + c * 9)) for x, y, v, c in MANG]
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            d = math.hypot(P[i][0] - P[j][0], P[i][1] - P[j][1])
            if d < 260:
                a = (1 - d / 260) * .55
                cv2.line(f, (int(P[i][0]), int(P[i][1])), (int(P[j][0]), int(P[j][1])), (150 + 80 * a, 120 + 60 * a, 90 + 40 * a), 1, cv2.LINE_AA)
    for x, y in P:
        cv2.circle(f, (int(x), int(y)), 3, (255, 230, 200), -1, cv2.LINE_AA)
    if LOGO_M is not None:  # logo tu giua thu nho bay len dau khung
        x = ease(doan(t, 0, .5)); sc = 1.0 + (0.52 - 1.0) * x; cy = 470 + (150 - 470) * x
        bgr, a = LOGO_M; w, h = int(bgr.shape[1] * sc), int(bgr.shape[0] * sc)
        if t < .4 and KL_MO:
            k0 = cv2.imread(KL_MO[0]).astype(np.float32); mm = ease(doan(t, 0, .4))
            f = k0 * (1 - mm) + f * mm
        dan(f, cv2.resize(bgr, (w, h)), cv2.resize(a, (w, h))[..., None], (W - w) / 2, cy - h / 2, 1.0)
    if MOV_MO is not None and t >= .5:
        fr = next(MOV_MO, None)
        if fr is not None: dan_mov(f, fr, 110)
    if t > D - .25: f += (255 - f) * ease(doan(t, D - .25, D)) * .6
    return f


# ---------- mot muc -> mot doan mp4 ----------
def _ket(m) -> Path:
    tep = m.get("tep") or DA.chung.get("the_ket") or "dh/kl/ket"
    if tep.startswith("kl_"):  # cach ghi cu cua video tri an: thu muc kl trong thu muc do hoa
        return DA.DH / "kl" / tep[3:]
    return DA.duong(tep)


def anh_nhan_ai(chu):
    """Dong nhan giong AI: nen toi mo, chu trang; cau dai thi thu chu cho vua khung."""
    co = 36
    fo = FB
    while fo.getlength(chu) > W - 250 and co > 22:
        co -= 2
        fo = ImageFont.truetype(_FONT_PD, co) if os.path.exists(_FONT_PD) else ImageFont.load_default(co)
    im = Image.new("RGBA", (int(fo.getlength(chu)) + 56, co + 26), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 14, fill=(14, 4, 6, 165))
    dr.text((im.width / 2, im.height / 2), chu, font=fo, fill=(255, 255, 255, 255), anchor="mm")
    a = np.array(im).astype(np.float32)
    return a[..., 2::-1].copy(), a[..., 3:] / 255.0


def khung_muc(m):
    """Khung cua muc m; canh ket them dong nhan giong AI o mep duoi, hien suot canh (khong sua file the ket goc)."""
    chu = bang.nhan_giong_ai(DA.chung, DA.L.get("pd", {})) if m["loai"] == "l" else ""
    if not chu:
        yield from _khung_muc(m)
        return
    bgr, a = anh_nhan_ai(chu)
    for f in _khung_muc(m):
        dan(f, bgr, a, (W - bgr.shape[1]) / 2, H - 54 - bgr.shape[0], 1.0)
        yield f


def _khung_muc(m):
    """sinh tung khung (float32 BGR) cua muc m"""
    D = m["dai"]; n = round(D * DA.FPS); lo = m["loai"]
    if lo == "l":
        p = _ket(m)
        if p.is_dir():
            fs = _khung_thu_muc(p)
            for i in range(n):
                yield cv2.imread(fs[min(i, len(fs) - 1)]).astype(np.float32)
        else:
            for fr in doc_mov(p, n):
                yield fr[..., :3].astype(np.float32)
        return
    if lo == "i":
        global MOV_MO
        p = DA.duong(DA.chung.get("chu_the_mo") or "dh/bo-chu-mo/chu-que-huong.mov")
        MOV_MO = doc_mov(p, n) if p.exists() else None
        for i in range(n): yield the_mo(i / DA.FPS, D)
        return
    if lo == "s":
        src = doc_clip(m["clip"], m["vao"], 1.0, n, "deshake=rx=32:ry=32,crop=iw*0.94:ih*0.94,scale=1920:1080" if m.get("on_dinh") else "")
    elif lo == "t":
        if m.get("the_3d"):  # the may ve kin khung: khong can clip nen
            src = (np.zeros((H, W, 3), np.uint8) for _ in range(n))
        else:
            clip, vao, toc = m["nen"]; src = doc_clip(clip, vao, toc, n)
    else:
        src = nguon_canh(m, n)
    movs = ban = the_mov = None
    if m.get("bochu") and tep_bo_chu(m).exists():
        movs = doc_mov(tep_bo_chu(m), n)
    if (lo == "s" or m.get("banner") or m.get("ban_tep")) and tep_banner(m).exists():
        ban = doc_mov(tep_banner(m), n)
    if lo == "t" and str(m.get("the", "")).lower().endswith((".mov", ".webm")):
        the_mov = doc_mov(DA.duong(m["the"]), n)
    mo_vao, mo_ra = m.get("mo_vao", 0), m.get("mo_ra", 0)
    for i, g in enumerate(src):
        t = i / DA.FPS
        f = nen_the(g, t) if lo == "t" and not m.get("the_3d") else g.astype(np.float32)
        if lo == "t":
            if the_mov is not None:
                fr = next(the_mov, None)
                if fr is not None: dan_mov(f, fr)
            else:
                ve_the(f, m, t, D)
        if "khoa" in m: ve_khoa(f, m, t, D, hook=(lo == "h"))
        if movs is not None and t >= 0.2:
            fr = next(movs, None)
            if fr is not None: dan_mov(f, fr, -90 + m.get("vi", (0, 0))[1], m.get("vi", (0, 0))[0])
        if ban is not None and t >= m.get("ban_t", 0.6):
            fr = next(ban, None)
            if fr is not None: dan_mov(f, fr, m.get("ban_dy", 0))
        if LOGO is not None: dan(f, LOGO[0], LOGO[1], W - LG_W - 96, 54)
        ve_pd(f, m, t)
        if lo == "h": chop(f, i)
        if mo_vao and i < mo_vao: f *= i / mo_vao
        if mo_ra and i >= n - mo_ra: f *= (n - 1 - i) / mo_ra
        yield f


def render(m):
    """Dung canh vao file tam, xong tron ven moi doi ten -- bi Dung giua chung thi canh cu con nguyen,
    khong de lai mp4 do dang mang ten that (lan sau may tuong la canh da dung xong)."""
    DA.RA.mkdir(parents=True, exist_ok=True)
    out = DA.RA / f"{m['id']}.mp4"; n = round(m["dai"] * DA.FPS)
    tam = DA.RA / f"{m['id']}.tam.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(DA.FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-threads", "2", "-r", str(DA.FPS), str(tam)],
                           stdin=subprocess.PIPE, creationflags=THAP)
    k = 0; last = None; xong = False
    try:
        for f in khung_muc(m):
            last = np.clip(f, 0, 255).astype(np.uint8); enc.stdin.write(last.tobytes()); k += 1
        while k < n and last is not None:  # nguon thieu khung: giu khung cuoi
            enc.stdin.write(last.tobytes()); k += 1
        enc.stdin.close(); enc.wait()
        if k == 0:
            raise RuntimeError(f"Cảnh {m['id']}: không đọc được khung nào (thiếu clip, thẻ mở/kết hoặc sai đường dẫn trong trang Chung)")
        if enc.returncode != 0:
            raise RuntimeError(f"Cảnh {m['id']}: ffmpeg dừng giữa chừng (mã {enc.returncode}) -> bấm lại Dựng cảnh")
        tam.replace(out)
        xong = True
    finally:
        if not xong:
            try:
                enc.stdin.close()
            except OSError:
                pass
            if enc.poll() is None:
                enc.kill()
            enc.wait()
            _xoa_tam(tam)
    return out, k


def _xoa_tam(tam: Path, lan: int = 20) -> None:
    """Xoa file tam sau khi tat ffmpeg. Windows co the con giu file mot luc (quet virus) -> thu lai;
    van khong xoa duoc thi bo qua (dung() xoa *.tam.mp4 cu truoc khi dung), khong che loi goc."""
    import time
    for _ in range(lan):
        try:
            tam.unlink(missing_ok=True)
            return
        except PermissionError:
            time.sleep(0.25)


def mot_khung(m, t):
    n = round(m["dai"] * DA.FPS); want = min(n - 1, int(t * DA.FPS))
    for i, f in enumerate(khung_muc(m)):
        if i == want:
            return np.clip(f, 0, 255).astype(np.uint8)
