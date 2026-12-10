#!/usr/bin/env python3
"""Khuon video "so sanh A - B" doc 9:16 (TikTok/Reels/Shorts): hai the canh nhau o tren, chu chay o giua (tu khoa
to mau), cac diem khac nhau cong don o duoi. Moi cau loi mot dong thoi gian; do dai cau lay tu giong doc that.

    python so_sanh_ab.py so-sanh.json --ra ra.mp4 --xem              # in nhip, khong ghi gi
    python so_sanh_ab.py so-sanh.json --tach-loi giong/              # ghi loi-01.txt... de doc giong
    python so_sanh_ab.py so-sanh.json --ra ra.mp4 --khung 3.2        # chup mot khung (ra.png) de soi
    python so_sanh_ab.py so-sanh.json --ra ra.mp4 --giong giong/     # dung that, ghep giong loi-01.wav...

so-sanh.json:
  {"kenh": "ATT NEWS", "tieu_de": "Quy dinh cu hay moi?",              (tuy chon)
   "a": {"ten": "Quy dinh cu", "anh": "a.jpg", "mau": "#37E6C4", "dau": "sai"},   anh/mau/dau tuy chon
   "b": {"ten": "Quy dinh moi", "dau": "dung"},
   "loi": [{"chu": "Truoc day phai *xin giay phep*", "ben": "a", "diem": "Xin giay phep", "doc": "..."}]}
  chu: chu hien tren man hinh, tu khoa boc trong *...*; doc: chu cho giong doc (mac dinh = chu bo dau *);
  ben: a | b | ca-hai (bo trong = khong nhan ben nao); diem: y ngan cong don duoi the ben do.

Nhip (hoc tu Cuongyd196/auto-compare-video, MIT): cau 1 vao 0,55 s; cau sau = truoc + do dai + 0,32 s (cung ben)
hoac 0,42 s (doi ben); chu ra = vao + do dai + 0,25 s; cau cuoi giu den het; video = cau cuoi xong + 1,5 s.
Khong keo gian khoang nghi de lap thoi gian — video ngan thi them cau. Tat dinh: cung vao -> cung ra.
Anh tren the phai la anh co quyen dung (ghi nguon nhu video thuong).
"""
from __future__ import annotations

import argparse
import functools
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, FPS = 1080, 1920, 30
VAO_DAU, NGHI_CUNG, NGHI_DOI, CHU_TRE, DUOI_CUOI = 0.55, 0.32, 0.42, 0.25, 1.5
GIAY_MOI_TU, TOI_THIEU = 0.30, 1.2
THE_X, THE_Y, THE_W, THE_H, THE_ANH = (120, 560), 110, 400, 680, 470
VS_R = 55
NHAN_Y = 838
CHU_X, CHU_Y, CHU_W, CHU_H = 110, 900, 860, 340
DIEM_Y, DIEM_H = 1280, 260            # 1540 tro xuong de trong cho chu/nut cua nen tang
CO_CHU, CO_NHO_NHAT, DONG_TOI_DA = 60, 44, 3
NEN, THE_NEN, THE_VIEN = (13, 10, 26), (23, 18, 44), (43, 35, 80)
CHU_MAU, PHU, HONG = (243, 241, 255), (144, 137, 176), (255, 79, 163)
MAU_A, MAU_B = "#37E6C4", "#FFB547"
BEN = {"a", "b", "ca-hai"}
DAU = {"dung", "sai"}
FONT_DAM = ["C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/Library/Fonts/Arial Bold.ttf"]
FONT_THUONG = ["C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
               "/Library/Fonts/Arial.ttf"]
_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


# ---------- font ----------
@functools.lru_cache(maxsize=64)
def font(co: int, dam: bool = True) -> ImageFont.FreeTypeFont:
    for p in (FONT_DAM if dam else FONT_THUONG):
        if Path(p).exists():
            return ImageFont.truetype(p, co)
    return ImageFont.load_default(size=co)


# ---------- noi dung ----------
def tach_tu_khoa(cau: str) -> list[tuple[str, bool]]:
    """'La *da* roi' -> [('La ', False), ('da', True), (' roi', False)]. Dau * le -> ValueError."""
    if cau.count("*") % 2:
        raise ValueError(f"dau * le (tu khoa chua dong): {cau!r}")
    return [(t, i % 2 == 1) for i, t in enumerate(cau.split("*")) if t]


def bo_sao(cau: str) -> str:
    return " ".join(cau.replace("*", "").split())


def kiem_spec(spec: dict) -> dict:
    """Kiem va chuan hoa so-sanh.json. Sai -> ValueError co noi ro cho sai."""
    if not isinstance(spec, dict):
        raise ValueError("so-sanh.json phai la mot object")
    ra = {"kenh": str(spec.get("kenh", "")).strip(), "tieu_de": str(spec.get("tieu_de", "")).strip()}
    for k, mau in (("a", MAU_A), ("b", MAU_B)):
        ben = spec.get(k)
        if not isinstance(ben, dict) or not str(ben.get("ten", "")).strip():
            raise ValueError(f"thieu ten ben {k.upper()} ({k}.ten)")
        m = ben.get("mau", mau)
        if not _HEX.match(str(m)):
            raise ValueError(f"{k}.mau phai dang #RRGGBB, dang la {m!r}")
        dau = ben.get("dau")
        if dau is not None and dau not in DAU:
            raise ValueError(f"{k}.dau chi nhan 'dung' hoac 'sai', dang la {dau!r}")
        ra[k] = {"ten": str(ben["ten"]).strip(), "mau": m, "dau": dau, "anh": ben.get("anh")}
    loi = spec.get("loi")
    if not isinstance(loi, list) or not loi:
        raise ValueError("can it nhat mot cau trong 'loi'")
    ra["loi"] = []
    for i, c in enumerate(loi, 1):
        if not isinstance(c, dict) or not str(c.get("chu", "")).strip():
            raise ValueError(f"cau {i}: thieu 'chu'")
        ben = c.get("ben") or None
        if ben is not None and ben not in BEN:
            raise ValueError(f"cau {i}: 'ben' chi nhan a | b | ca-hai, dang la {ben!r}")
        tach_tu_khoa(c["chu"])
        diem = str(c.get("diem", "")).strip() or None
        if diem and ben not in ("a", "b"):
            raise ValueError(f"cau {i}: 'diem' can ben a hoac b")
        ra["loi"].append({"chu": c["chu"].strip(), "ben": ben, "diem": diem,
                          "doc": str(c.get("doc") or bo_sao(c["chu"])).strip()})
    return ra


def xep_chu(cau: str):
    """Xep cau vao vung chu (CHU_W, toi da 3 dong), co chu tu 60 lui dan toi 44.
    Tra ([dong = [(doan, la_tu_khoa)]], co_chu). Khong vua -> ValueError."""
    tu = [(w, kw) for doan, kw in tach_tu_khoa(cau) for w in doan.split()]

    def ngat(f, rong):
        dong, hien = [], []
        for w, kw in tu:
            thu = hien + [(w, kw)]
            if hien and f.getlength(" ".join(x for x, _ in thu)) > rong:
                dong.append(hien)
                hien = [(w, kw)]
            else:
                hien = thu
        return dong + ([hien] if hien else [])

    for co in range(CO_CHU, CO_NHO_NHAT - 1, -2):
        f = font(co)
        dong = ngat(f, CHU_W)
        if len(dong) <= DONG_TOI_DA and all(f.getlength(" ".join(x for x, _ in d)) <= CHU_W for d in dong):
            # can dong: thu hep be rong toi khi so dong tang -> tranh mot chu le loi o dong cuoi
            lo, hi = CHU_W // 3, CHU_W
            while hi - lo > 4:
                giua = (lo + hi) // 2
                if len(ngat(f, giua)) == len(dong):
                    hi = giua
                else:
                    lo = giua
            dong = ngat(f, hi)
            return [_gop(d) for d in dong], co
    raise ValueError(f"cau qua dai cho {DONG_TOI_DA} dong — tach thanh hai cau: {bo_sao(cau)[:60]}...")


def _gop(dong):
    """[(tu, kw)] -> [(doan, kw)]: gop tu lien nhau cung loai, khoang trang theo sau doan truoc."""
    ra = []
    for i, (w, kw) in enumerate(dong):
        chu = w + (" " if i < len(dong) - 1 else "")
        if ra and ra[-1][1] == kw:
            ra[-1] = (ra[-1][0] + chu, kw)
        else:
            ra.append((chu, kw))
    return ra


# ---------- nhip ----------
def uoc_do_dai(chu: str) -> float:
    return round(max(TOI_THIEU, len(bo_sao(chu).split()) * GIAY_MOI_TU), 3)


def dong_thoi_gian(loi: list[dict], dai: list[float]) -> dict:
    cau, t, ben_truoc = [], VAO_DAU, None
    for i, (c, d) in enumerate(zip(loi, dai)):
        if i:
            t = cau[-1]["vao"] + cau[-1]["dai"] + (NGHI_CUNG if c.get("ben") == ben_truoc else NGHI_DOI)
        cau.append({"vao": round(t, 3), "dai": round(d, 3), "ra": round(t + d + CHU_TRE, 3), "ben": c.get("ben")})
        ben_truoc = c.get("ben")
    tong = round(cau[-1]["vao"] + cau[-1]["dai"] + DUOI_CUOI, 3)
    cau[-1]["ra"] = tong
    return {"cau": cau, "tong": tong}


def do_dai_file(p: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                          "default=nw=1:nk=1", str(p)], capture_output=True, text=True)
    try:
        return round(float(out.stdout.strip()), 3)
    except ValueError:
        raise ValueError(f"khong doc duoc do dai {p.name}") from None


def tim_giong(thu_muc: Path, n: int) -> list[Path]:
    ra, thieu = [], []
    for i in range(1, n + 1):
        f = next((thu_muc / f"loi-{i:02d}{d}" for d in (".wav", ".mp3", ".m4a")
                  if (thu_muc / f"loi-{i:02d}{d}").exists()), None)
        (ra if f else thieu).append(f or f"loi-{i:02d}")
    if thieu:
        raise ValueError(f"thieu file giong: {', '.join(thieu)}")
    return ra


# ---------- ve ----------
def e_ra3(p): return 1 - (1 - p) ** 3          # power3.out
def e_ra2(p): return 1 - (1 - p) ** 2          # power2.out
def e_vao2(p): return p * p                    # power2.in
def _p(t, bd, dai): return min(1.0, max(0.0, (t - bd) / dai))


def _rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def _nen() -> Image.Image:
    im = Image.new("RGB", (W, H), NEN)
    lop = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(lop)
    for (cx, cy, r, mau, a) in ((260, 120, 280, HONG, 0.35), (220, 1085, 320, (55, 230, 196), 0.28)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=tuple(int(c * a) for c in mau))
    sang = np.asarray(im, dtype=np.uint16) + np.asarray(lop.filter(ImageFilter.GaussianBlur(60)), dtype=np.uint16)
    return Image.fromarray(np.minimum(sang, 255).astype(np.uint8))


def _the(ben: dict, chu_cai: str, goc: Path | None) -> Image.Image:
    im = Image.new("RGBA", (THE_W, THE_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, THE_W - 1, THE_H - 1], 28, fill=THE_NEN + (255,), outline=THE_VIEN + (255,), width=2)
    mau = _rgb(ben["mau"])
    o = (20, 20, THE_W - 20, 20 + THE_ANH)
    if ben.get("anh"):
        p = Path(ben["anh"])
        p = p if p.is_absolute() or goc is None else goc / p
        if not p.exists():
            raise ValueError(f"khong thay anh {p}")
        anh = ImageOps.fit(Image.open(p).convert("RGB"), (o[2] - o[0], o[3] - o[1]), Image.LANCZOS)
        mat = Image.new("L", anh.size, 0)
        ImageDraw.Draw(mat).rounded_rectangle([0, 0, anh.width - 1, anh.height - 1], 20, fill=255)
        im.paste(anh, o[:2], mat)
    else:
        d.rounded_rectangle(o, 20, fill=tuple(int(c * 0.22) for c in mau) + (255,))
        f = font(220)
        d.text(((o[0] + o[2]) / 2, (o[1] + o[3]) / 2), chu_cai, font=f, fill=mau + (255,), anchor="mm")
    # ten: toi da 2 dong, co lui dan cho vua
    for co in range(46, 25, -2):
        f = font(co)
        dong = _ngat(ben["ten"], f, THE_W - 40)
        if len(dong) <= 2:
            break
    y0 = o[3] + (THE_H - o[3] - len(dong) * co * 1.2) / 2
    for i, dg in enumerate(dong[:2]):
        d.text((THE_W / 2, y0 + i * co * 1.2), dg, font=f, fill=mau + (255,), anchor="ma")
    return im


def _ngat(chu, f, rong):
    dong, hien = [], ""
    for w in chu.split():
        thu = (hien + " " + w).strip()
        if hien and f.getlength(thu) > rong:
            dong.append(hien)
            hien = w
        else:
            hien = thu
    return dong + ([hien] if hien else [])


def _huy_hieu(dung: bool, mau) -> Image.Image:
    s = 4
    im = Image.new("RGBA", (64 * s, 64 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, 64 * s - 1, 64 * s - 1], fill=(mau if dung else THE_VIEN) + (255,))
    w = 7 * s
    if dung:
        d.line([(18 * s, 33 * s), (28 * s, 43 * s), (47 * s, 22 * s)], fill=NEN + (255,), width=w, joint="curve")
    else:
        d.line([(21 * s, 21 * s), (43 * s, 43 * s)], fill=CHU_MAU + (255,), width=w)
        d.line([(43 * s, 21 * s), (21 * s, 43 * s)], fill=CHU_MAU + (255,), width=w)
    return im.resize((64, 64), Image.LANCZOS)


def _anh_chu(dong, co) -> tuple[Image.Image, list[tuple[int, int, int, int]]]:
    """Anh RGBA cua mot cau + hop cac tu khoa (de ve vach to sang)."""
    f = font(co)
    cao = int(co * 1.22)
    im = Image.new("RGBA", (CHU_W, cao * len(dong)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    hop = []
    for i, dg in enumerate(dong):
        rong = sum(f.getlength(t) for t, _ in dg)
        x = (CHU_W - rong) / 2
        y = i * cao
        for t, kw in dg:
            d.text((x, y), t, font=f, fill=(HONG if kw else CHU_MAU) + (255,))
            if kw:
                hop.append((int(x), int(y + co * 1.08), int(x + f.getlength(t.rstrip())), int(y + co * 1.08) + 6))
            x += f.getlength(t)
    return im, hop


def _mo(im: Image.Image, a: float) -> Image.Image:
    if a >= 0.999:
        return im
    r = im.copy()
    r.putalpha(r.getchannel("A").point(lambda v: int(v * a)))
    return r


class Ve:
    def __init__(self, spec: dict, tl: dict, goc: Path | None):
        self.spec, self.tl = spec, tl
        self.nen = _nen()
        self.the = [_the(spec["a"], "A", goc), _the(spec["b"], "B", goc)]
        self.mau = [_rgb(spec["a"]["mau"]), _rgb(spec["b"]["mau"])]
        self.chu = [_anh_chu(*xep_chu(c["chu"])) for c in spec["loi"]]
        self.hh = [_huy_hieu(spec[k]["dau"] == "dung", self.mau[i]) if spec[k]["dau"] else None
                   for i, k in enumerate("ab")]
        nhan = " · ".join(x for x in (spec["kenh"], spec["tieu_de"] or
                                      f"{spec['a']['ten']} hay {spec['b']['ten']}?") if x).upper()
        f = font(22)
        while f.size > 14 and f.getlength(nhan) > CHU_W:
            f = font(f.size - 1)
        self.nhan = Image.new("RGBA", (CHU_W, 40), (0, 0, 0, 0))
        ImageDraw.Draw(self.nhan).text((CHU_W / 2, 20), nhan, font=f, fill=PHU + (255,), anchor="mm")
        self.diem = []                     # (vao, ben 0/1, thu tu trong ben, anh)
        dem = [0, 0]
        fd = font(38)
        for c, cau in zip(spec["loi"], tl["cau"]):
            if c["diem"]:
                b = 0 if c["ben"] == "a" else 1
                dong = _ngat("• " + c["diem"], fd, THE_W - 10)[:2]
                im = Image.new("RGBA", (THE_W, 46 * len(dong)), (0, 0, 0, 0))
                for j, dg in enumerate(dong):
                    ImageDraw.Draw(im).text((0, j * 46), dg, font=fd, fill=self.mau[b] + (255,))
                self.diem.append((cau["vao"] + 0.2, b, dem[b], im))
                dem[b] += 1
        self._co = {}

    def _trang_thai(self, i):
        """(co, do dam) cua hai the khi cau i dang noi."""
        if i < 0:
            return [(1.0, 1.0), (1.0, 1.0)]
        ben = self.tl["cau"][i]["ben"]
        if i == len(self.tl["cau"]) - 1 and any(self.hh):
            ben = None
        if ben == "a":
            return [(1.05, 1.0), (0.96, 0.55)]
        if ben == "b":
            return [(0.96, 0.55), (1.05, 1.0)]
        return [(1.0, 1.0), (1.0, 1.0)]

    def _the_co(self, k, co, a):
        key = (k, round(co, 3), round(a, 2))
        if key not in self._co:
            im = self.the[k]
            if abs(co - 1) > 1e-3:
                im = im.resize((max(1, round(THE_W * co)), max(1, round(THE_H * co))), Image.BILINEAR)
            self._co[key] = _mo(im, a)
        return self._co[key]

    def khung(self, t: float) -> Image.Image:
        fr = self.nen.copy()
        cau = self.tl["cau"]
        i = max([j for j, c in enumerate(cau) if c["vao"] <= t], default=-1)
        dau, cuoi = self._trang_thai(i - 1), self._trang_thai(i)
        p = e_ra2(_p(t, cau[i]["vao"], 0.4)) if i >= 0 else 1.0
        for k in (0, 1):
            vao = e_ra3(_p(t, 0.15 * k, 0.5))
            if vao <= 0:
                continue
            co = (dau[k][0] + (cuoi[k][0] - dau[k][0]) * p) * vao
            a = (dau[k][1] + (cuoi[k][1] - dau[k][1]) * p) * vao
            im = self._the_co(k, co, a)
            cx, cy = THE_X[k] + THE_W / 2, THE_Y + THE_H / 2
            fr.paste(im, (round(cx - im.width / 2), round(cy - im.height / 2)), im)
            hh = self.hh[k]
            if hh is not None and i == len(cau) - 1:
                q = e_ra3(_p(t, cau[i]["vao"] + 0.15 + 0.1 * k, 0.3))
                if q > 0:
                    s = max(1, round(64 * (0.6 + 0.4 * q)))
                    h2 = _mo(hh.resize((s, s), Image.LANCZOS), q)
                    fr.paste(h2, (THE_X[k] + THE_W - 32 - s // 2, THE_Y + 40 - s // 2), h2)
        d = ImageDraw.Draw(fr)
        v = e_ra3(_p(t, 0.45, 0.4))
        if v > 0:
            r = VS_R * (0.5 + 0.5 * v)
            cx, cy = W / 2, THE_Y + THE_H / 2
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=HONG, outline=NEN, width=6)
            d.text((cx, cy), "VS", font=font(max(8, round(34 * v))), fill=CHU_MAU, anchor="mm")
        q = e_ra3(_p(t, 0.15, 0.4))
        if q > 0:
            n = _mo(self.nhan, q)
            fr.paste(n, (CHU_X, round(NHAN_Y + 12 * (1 - q))), n)
        if i >= 0:
            c = cau[i]
            im, hop = self.chu[i]
            if t < c["ra"] or i == len(cau) - 1:
                q = e_ra3(_p(t, c["vao"], 0.35))
                dy, a = 24 * (1 - q), q
                if i < len(cau) - 1:
                    r = e_vao2(_p(t, c["ra"], 0.2))
                    dy, a = dy - 16 * r, a * (1 - r)
                if a > 0:
                    y = CHU_Y + (CHU_H - im.height) / 2 + dy
                    for j, (x0, y0, x1, y1) in enumerate(hop):
                        g = e_ra3(_p(t, c["vao"] + 0.2 + 0.08 * j, 0.3))
                        if g > 0:
                            d.rectangle([CHU_X + x0, y + y0, CHU_X + x0 + (x1 - x0) * g, y + y1],
                                        fill=tuple(int(v * a) + int(n * (1 - a)) for v, n in zip(HONG, NEN)))
                    m = _mo(im, a)
                    fr.paste(m, (CHU_X, round(y)), m)
        for vao, b, so, im in self.diem:
            q = e_ra3(_p(t, vao, 0.3))
            if q > 0:
                m = _mo(im, q)
                y = DIEM_Y + sum(x[3].height + 12 for x in self.diem if x[1] == b and x[2] < so)
                if y + im.height <= DIEM_Y + DIEM_H:
                    fr.paste(m, (round(THE_X[b] + 20 * (1 - q)), y), m)
        return fr


# ---------- dung ----------
def dung(spec, tl, goc, ra: Path, giong: list[Path] | None):
    ve = Ve(spec, tl, goc)
    n = round(tl["tong"] * FPS)
    lenh = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
            "-r", str(FPS), "-i", "-"]
    if giong:
        for g in giong:
            lenh += ["-i", str(g)]
        tron = ";".join(f"[{k + 1}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(c['vao'] * 1000)}:all=1"
                        f"[g{k}]" for k, c in enumerate(tl["cau"]))
        tron += ";" + "".join(f"[g{k}]" for k in range(len(giong))) + \
            f"amix=inputs={len(giong)}:normalize=0:dropout_transition=0,apad=whole_dur={tl['tong']:.3f}[a]"
        lenh += ["-filter_complex", tron, "-map", "0:v", "-map", "[a]"]
    else:   # tieng phai huu han: tieng vo han + hinh cham (doc tu stdin) lam ffmpeg quay mai khong doc hinh
        lenh += ["-f", "lavfi", "-t", f"{tl['tong']:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
                 "-map", "0:v", "-map", "1:a"]
    lenh += ["-t", f"{tl['tong']:.3f}", "-c:v", "libx264", "-preset", "faster", "-crf", "20", "-threads", "2",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(ra)]
    p = subprocess.Popen(lenh, stdin=subprocess.PIPE)
    try:
        for k in range(n):
            p.stdin.write(ve.khung(k / FPS).tobytes())
    finally:
        p.stdin.close()
    if p.wait():
        raise subprocess.CalledProcessError(p.returncode, "ffmpeg")


def in_bang(spec, tl, co_giong):
    print(f"So sanh: {spec['a']['ten']}  VS  {spec['b']['ten']}   ({'giong that' if co_giong else 'uoc do dai'})")
    print(f"{'#':>2}  {'vao':>6}  {'dai':>5}  {'ben':<6}  chu")
    for k, (c, n) in enumerate(zip(tl["cau"], spec["loi"]), 1):
        print(f"{k:>2}  {c['vao']:>6.2f}  {c['dai']:>5.2f}  {(c['ben'] or '-'):<6}  {bo_sao(n['chu'])[:60]}")
    print(f"Tong: {tl['tong']:.2f} s, {round(tl['tong'] * FPS)} khung {W}x{H} @ {FPS}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Khuon video so sanh A - B doc 9:16")
    ap.add_argument("spec", type=Path)
    ap.add_argument("--ra", type=Path, help="file mp4 ra")
    ap.add_argument("--giong", type=Path, help="thu muc loi-01.wav... (do dai that + ghep tieng)")
    ap.add_argument("--xem", action="store_true", help="chi in nhip, khong ghi gi")
    ap.add_argument("--khung", type=float, help="chup mot khung tai giay nay ra <ra>.png")
    ap.add_argument("--tach-loi", type=Path, help="ghi loi-01.txt... (chu cho giong doc) vao thu muc nay")
    a = ap.parse_args(argv)
    try:
        spec = kiem_spec(json.loads(a.spec.read_text(encoding="utf-8")))
        for c in spec["loi"]:
            xep_chu(c["chu"])
        if a.tach_loi:
            if a.xem:
                print(f"(xem) se ghi {len(spec['loi'])} file loi-XX.txt vao {a.tach_loi}")
                return 0
            a.tach_loi.mkdir(parents=True, exist_ok=True)
            for k, c in enumerate(spec["loi"], 1):
                (a.tach_loi / f"loi-{k:02d}.txt").write_text(c["doc"] + "\n", encoding="utf-8")
            print(f"Da ghi {len(spec['loi'])} file vao {a.tach_loi} — doc giong tung file, dat ten loi-XX.wav")
            return 0
        giong = tim_giong(a.giong, len(spec["loi"])) if a.giong else None
        dai = [do_dai_file(g) for g in giong] if giong else [uoc_do_dai(c["doc"]) for c in spec["loi"]]
        tl = dong_thoi_gian(spec["loi"], dai)
        goc = a.spec.resolve().parent
        if a.xem:
            in_bang(spec, tl, bool(giong))
            return 0
        if not a.ra:
            raise ValueError("can --ra")
        if a.khung is not None:
            png = a.ra.with_suffix(".png")
            Ve(spec, tl, goc).khung(a.khung).save(png)
            print(f"Da chup khung {a.khung:.2f} s -> {png}")
            return 0
        if not shutil.which("ffmpeg"):
            raise ValueError("can ffmpeg trong PATH")
        in_bang(spec, tl, bool(giong))
        a.ra.parent.mkdir(parents=True, exist_ok=True)
        dung(spec, tl, goc, a.ra, giong)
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
