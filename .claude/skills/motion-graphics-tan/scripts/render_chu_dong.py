"""Chu dong vao / ra / lap (24 kieu) -> .mov nen trong suot co tieng dong, hoac trang xem truoc chay lap trong trinh duyet.

    python skills/motion-graphics-tan/scripts/render_chu_dong.py --ds                                  # liet ke kieu
    python skills/motion-graphics-tan/scripts/render_chu_dong.py --trang D:/tam/chu-dong               # xem-truoc.html (24 o chay lap)
    python skills/motion-graphics-tan/scripts/render_chu_dong.py --chu "AN THẠNH THỦY" --vao nay --ra tan-chu --lap song --xem
    python skills/motion-graphics-tan/scripts/render_chu_dong.py --chu "..." --vao nay --ra tan-chu --ra-thu D:/tam/chu-dong

Thu vien chuyen dong: assets/chu-dong/chu-dong.js (mot nguon cho mau HyperFrames va trang xem truoc).
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from render_tieu_de import CAU_HINH, _npx, gan_mac_dinh, kiem  # noqa: E402

GOC = Path(__file__).resolve().parents[1] / "assets" / "chu-dong"
FONT = Path(__file__).resolve().parents[1] / "assets" / "tieu-de-preset" / "fonts"
FONT_CO = ["Anton VN", "Oswald VN", "Paytone One VN", "Bungee VN", "Lobster VN", "Pacifico VN", "Dancing Script VN", "Great Vibes VN"]


def doc_kieu() -> dict[str, list[str]]:
    """{"VAO": [...], "RA": [...], "LAP": [...]} doc tu chu-dong.js (moi kieu mot dong `"ten": (`)."""
    js = (GOC / "chu-dong.js").read_text(encoding="utf-8")
    ra = {}
    for nhom in ("VAO", "RA", "LAP"):
        khoi = js[js.index(f"const {nhom} = {{"):]
        khoi = khoi[: khoi.index("\n  };")]
        ra[nhom] = re.findall(r'^\s+"([\w-]+)": \(', khoi, re.M)
    return ra


KIEU = doc_kieu()

# Tieng hop voi kieu vao / ra (scripts/sfx + tieng_them). None = im (chuyen dong nhe khong can tieng).
TIENG_VAO = {"mo-dan": None, "truot-len": "whoosh", "truot-ngang": "whoosh", "phong-to": "pop", "dap": "dap",
             "nay": "bong_bong", "go-chu": "typing", "lat-chu": "lat_trang", "gian-chu": "whoosh-nhe", "lo-dien": "whoosh"}
TIENG_RA = {"mo-dan-ra": None, "truot-xuong": None, "bay-len": "whoosh-ra", "thu-nho": "whoosh-ra", "xoay-ra": "whoosh-ra",
            "lat-ra": None, "tan-chu": "whoosh-ra", "xoa-chu": "xoa"}


def so_ky_tu(chu: str) -> int:
    return max(1, len(re.sub(r"\s+", "", chu)))


def ra_dai(ra: str, n: int) -> float:
    """Do dai hieu ung ra (giay), giong cong thuc trong chu-dong.js."""
    def g(toi, moi):
        return min(moi, toi / max(1, n)) * n
    return min(0.9, {"mo-dan-ra": 0.45, "truot-xuong": 0.35 + g(0.3, 0.02), "bay-len": 0.4 + g(0.3, 0.025), "thu-nho": 0.4,
                     "xoay-ra": 0.45, "lat-ra": 0.35 + g(0.3, 0.02), "tan-chu": 0.72, "xoa-chu": g(0.6, 0.04)}[ra])


def ke_am(chu: str, vao: str, ra: str, giay: float) -> list[tuple[float, str]]:
    n = so_ky_tu(chu)
    moc: list[tuple[float, str]] = []
    tv = TIENG_VAO[vao]
    if tv == "typing":
        moc.append((0.05, f"typing:{min(0.06, 1.2 / n) * n:.3f}:{n}"))
    elif tv == "dap":
        moc += [(0.0, "whoosh-nhanh"), (0.37, "impact")]
    elif tv:
        moc.append((0.05, tv))
    tr = TIENG_RA[ra]
    if tr:
        moc.append((round(max(0.3, giay - ra_dai(ra, n) - 0.05), 3), tr))
    return moc


def tieng(chu: str, vao: str, ra: str, giay: float, wav: Path) -> None:
    import tieng_them
    from sfx.mix import Mix
    from sfx.synth import impact, pop, whoosh
    mix = Mix(giay, seed=7)
    for t, ten in ke_am(chu, vao, ra, giay):
        if ten.startswith("typing:"):
            _, dai, n = ten.split(":")
            mix.typing(t, t + float(dai), int(n))
        elif ten == "whoosh":
            mix.put(t, whoosh(0.45, 300, 2800, peak=0.6), 0.22, -0.2)
        elif ten == "whoosh-nhe":
            mix.put(t, whoosh(0.8, 200, 1400, peak=0.7), 0.14)
        elif ten == "whoosh-nhanh":
            mix.put(t, whoosh(0.3, 500, 4200, peak=0.85), 0.22)
        elif ten == "whoosh-ra":
            mix.put(t, whoosh(0.45, 2600, 300, peak=0.35), 0.16, 0.3)
        elif ten == "impact":
            mix.put(t, impact(0.7), 0.3)
        elif ten == "pop":
            mix.put(t + 0.25, pop(880.0, 440.0), 0.2)
        elif ten == "xoa":
            mix.put(t, tieng_them.tao("bung_tay"), 0.12)
        else:
            mix.put(t, tieng_them.tao(ten), 0.18)
    mix.master(target_lufs=-20.0)
    mix.write(str(wav))


def chen(html: str) -> str:
    html = html.replace("/*FONTS*/", (FONT / "font-face.css").read_text(encoding="utf-8"), 1)
    return html.replace("/*CHU_DONG*/", (GOC / "chu-dong.js").read_text(encoding="utf-8"), 1)


def dung_html(giay: float, doc: bool, trong_suot: bool) -> str:
    if giay < 1.5:
        raise SystemExit("--giay toi thieu 1.5")
    html = chen((GOC / "index.html").read_text(encoding="utf-8"))
    if trong_suot:
        html = html.replace("--nen: #8a8f96", "--nen: transparent", 1)
    if doc:
        html = html.replace('data-width="1920" data-height="1080"', 'data-width="1080" data-height="1920"')
        html = html.replace("width=1920, height=1080", "width=1080, height=1920").replace(
            'data-resolution="landscape"', 'data-resolution="portrait"')
    return re.sub(r'data-duration="[\d.]+"', f'data-duration="{giay:g}"', html)


def chep_font(dich: Path) -> None:
    shutil.copytree(FONT, dich / "assets" / "fonts", ignore=shutil.ignore_patterns("*.css", "*.md"), dirs_exist_ok=True)


def trang(thu: Path) -> Path:
    thu.mkdir(parents=True, exist_ok=True)
    chep_font(thu)
    out = thu / "xem-truoc.html"
    out.write_text(chen((GOC / "xem-truoc.html").read_text(encoding="utf-8")), encoding="utf-8")
    return out


def ten_ra(b: dict, doc: bool) -> str:
    return f"chu-{b['vao']}-{b['lap']}-{b['ra']}{'-doc' if doc else ''}.mov"


def xuat(b: dict, giay: float, doc: bool, thu: Path, co_tieng: bool) -> Path:
    thu.mkdir(parents=True, exist_ok=True)
    mov = (thu / ten_ra(b, doc)).resolve()
    with tempfile.TemporaryDirectory(prefix="chu-dong-", ignore_cleanup_errors=True) as t:
        tam = Path(t).resolve()
        (tam / "index.html").write_text(gan_mac_dinh(dung_html(giay, doc, True), b), encoding="utf-8")
        chep_font(tam)
        (tam / "hyperframes.json").write_text(json.dumps(CAU_HINH), encoding="utf-8")
        (tam / "bien.json").write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
        kiem(tam, "chu-dong")
        r = _npx("render", "--workers", "1", "--no-browser-gpu", "--format", "mov", "--quality", "delivery",
                 "--variables-file", "bien.json", "-o", str(mov), cwd=tam)
        if r.returncode or not mov.exists():
            raise SystemExit(f"render loi:\n{r.stdout[-1200:]}\n{r.stderr[-1200:]}")
    if co_tieng and ke_am(b["chu"], b["vao"], b["ra"], giay):
        wav = mov.with_suffix(".wav")
        tieng(b["chu"], b["vao"], b["ra"], giay, wav)
        tmp = mov.with_name(mov.stem + ".tam.mov")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(mov), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "pcm_s16le", "-t", f"{giay:g}", str(tmp)], check=True)
        tmp.replace(mov)
        wav.unlink(missing_ok=True)
    print("->", mov)
    return mov


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--chu", default="AN THẠNH THỦY")
    ap.add_argument("--vao", default="truot-len")
    ap.add_argument("--ra", default="mo-dan-ra")
    ap.add_argument("--lap", default="khong")
    ap.add_argument("--font", default="Anton VN", help=", ".join(FONT_CO))
    ap.add_argument("--mau", default="#ffffff")
    ap.add_argument("--vien", default="#00164E", help="mau vien, 'none' = khong vien")
    ap.add_argument("--co", type=float, default=150, help="co chu (px tren khung cao 1080)")
    ap.add_argument("--giay", type=float, default=3.0)
    ap.add_argument("--doc", action="store_true", help="khung doc 1080x1920")
    ap.add_argument("--khong-tieng", action="store_true")
    ap.add_argument("--xem", action="store_true", help="chay kho: in se lam gi + moc tieng, khong render")
    ap.add_argument("--ds", action="store_true", help="liet ke kieu")
    ap.add_argument("--trang", type=Path, help="ghi trang xem truoc 24 kieu vao thu muc nay")
    ap.add_argument("--ra-thu", type=Path, default=Path(tempfile.gettempdir()) / "chu-dong", help="thu muc xuat .mov")
    a = ap.parse_args(argv)
    if a.ds:
        for nhom, ds in KIEU.items():
            print(f"{nhom:4} {', '.join(ds)}")
        return 0
    if a.trang:
        if a.xem:
            print(f"SE LAM (chua chay): {a.trang / 'xem-truoc.html'} + font")
            return 0
        print("->", trang(a.trang))
        return 0
    loi = [f"--{n} {v}" for n, v, nhom in (("vao", a.vao, "VAO"), ("ra", a.ra, "RA"), ("lap", a.lap, "LAP")) if v not in KIEU[nhom]]
    if a.font not in FONT_CO:
        loi.append(f"--font {a.font}")
    if loi:
        print("khong co kieu:", ", ".join(loi), "(xem --ds)")
        return 2
    b = {"chu": a.chu, "vao": a.vao, "ra": a.ra, "lap": a.lap, "font": a.font, "mau": a.mau, "vien": a.vien, "co": a.co}
    if a.xem:
        print(f"SE LAM (chua chay): {'9:16' if a.doc else '16:9'} {a.giay:g}s -> {a.ra_thu / ten_ra(b, a.doc)}")
        print("  " + " / ".join(f"{k}={v!r}" for k, v in b.items()))
        if not a.khong_tieng:
            for t, ten in ke_am(a.chu, a.vao, a.ra, a.giay):
                print(f"  tieng {t:5.2f}s  {ten}")
        return 0
    try:
        xuat(b, a.giay, a.doc, a.ra_thu, not a.khong_tieng)
    except SystemExit as e:
        if e.code not in (0, None):
            print("LOI:", e.code)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
