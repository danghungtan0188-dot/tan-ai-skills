"""Bo loc mau LUT: tao LUT tu cong thuc, ap LUT co do manh cho video/anh, xem thu bang anh.

    python tai-nguyen/ap_lut.py --ds                                   # liet ke LUT
    python tai-nguyen/ap_lut.py --tao                                  # cong-thuc.json -> lut/*.cube (khong can mang)
    python tai-nguyen/ap_lut.py vao.mp4 ra.mp4 --lut dien-anh --manh 0.7 [--xem]
    python tai-nguyen/ap_lut.py anh.jpg ra.jpg --lut nang-chieu          # anh cung duoc
    python tai-nguyen/ap_lut.py vao.mp4 ra.mp4 --lut D:/luts/cua-toi.cube  # LUT ngoai (.cube)
    python tai-nguyen/ap_lut.py --bang lut/xem/bang.jpg [--nguon anh.jpg]  # bang so sanh moi LUT tren mot anh

--manh 0..1: tron anh goc va anh da loc (1 = du LUT). Khong ghi de file vao. ffmpeg -threads 2 cho may nhe.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

GOC = Path(__file__).resolve().parent / "lut"
CT = GOC / "cong-thuc.json"
MUC = 5          # Hald muc 5 -> LUT 25x25x25 (du min cho loc mau, file ~0,4 MB)
ANH = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def cong_thuc() -> dict[str, dict]:
    return {k: v for k, v in json.loads(CT.read_text(encoding="utf-8")).items() if not k.startswith("_")}


def hald_sang_cube(png: Path, cube: Path, ten: str, mo_ta: str) -> None:
    """Hald CLUT (r chay nhanh nhat, roi g, roi b) -> .cube (cung thu tu r nhanh nhat)."""
    a = np.asarray(Image.open(png).convert("RGB"), dtype=np.float64).reshape(-1, 3) / 255.0
    n = round(len(a) ** (1 / 3))
    assert n ** 3 == len(a), f"{png}: khong phai Hald CLUT"
    dong = [f'TITLE "{ten}"', "# Tu lam bang tai-nguyen/ap_lut.py --tao (ATT NEWS). Giay phep: CC0.",
            f"LUT_3D_SIZE {n}", "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0"]
    dong += [f"{r:.6f} {g:.6f} {b:.6f}" for r, g, b in a]
    cube.write_text("\n".join(dong) + "\n", encoding="ascii", newline="\n")


def tao() -> list[Path]:
    ra = []
    with tempfile.TemporaryDirectory() as td:
        for ten, v in cong_thuc().items():
            png = Path(td) / f"{ten}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"haldclutsrc={MUC}", "-vf",
                            f"{v['f']},format=rgb24", "-frames:v", "1", str(png)], check=True)
            cube = GOC / f"{ten}.cube"
            hald_sang_cube(png, cube, ten, v["n"])
            ra.append(cube)
    return ra


def tim_lut(lut: str) -> Path:
    p = Path(lut)
    if p.suffix.lower() == ".cube" and p.exists():
        return p.resolve()
    p = GOC / f"{lut}.cube"
    if not p.exists() and lut in cong_thuc():
        tao()                      # .cube khong luu trong git: tao lai tu cong thuc (tat dinh)
    if not p.exists():
        raise SystemExit(f"khong co LUT '{lut}'. Xem --ds")
    return p


def duong_ffmpeg(p: Path) -> str:
    """Duong dan an toan trong chuoi filter ffmpeg (Windows: C\\:/...)."""
    return p.as_posix().replace(":", "\\:").replace("'", "\\'")


def bo_loc(lut: Path, manh: float) -> str:
    l = f"lut3d=file='{duong_ffmpeg(lut)}':interp=tetrahedral"
    if manh >= 0.999:
        return f"format=rgb24,{l}"
    return f"format=rgb24,split[g][x];[x]{l}[l];[l][g]blend=all_mode=normal:all_opacity={manh:.3f}"


def lenh(vao: Path, ra: Path, lut: Path, manh: float) -> list[str]:
    c = ["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(vao), "-filter_complex", bo_loc(lut, manh)]
    if vao.suffix.lower() in ANH:
        return c + ["-frames:v", "1", str(ra)]
    return c + ["-c:v", "libx264", "-preset", "faster", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
                "-movflags", "+faststart", str(ra)]


def anh_thu(ra: Path) -> Path:
    """Anh thu tu ve (khong lay anh nguoi khac): troi, cay, da nguoi, thang xam, mau co ban."""
    w, h = 640, 360
    y = np.linspace(0, 1, h)[:, None, None]
    a = np.zeros((h, w, 3))
    a[:] = (1 - y) * np.array([.45, .65, .92]) + y * np.array([.85, .9, .95])        # troi
    a[200:, :] = np.array([.22, .45, .18])                                           # co
    a[230:, :] = np.array([.42, .32, .22])                                           # dat
    im = Image.fromarray((a * 255).astype("uint8"))
    d = ImageDraw.Draw(im)
    for i, mau in enumerate([(233, 196, 170), (205, 150, 120), (160, 105, 80), (98, 64, 48)]):   # da nguoi
        d.ellipse((30 + i * 75, 120, 95 + i * 75, 190), fill=mau)
    for i, mau in enumerate([(200, 40, 40), (240, 180, 30), (40, 150, 60), (30, 90, 200), (150, 60, 160), (250, 250, 250)]):
        d.rectangle((340 + i * 48, 120, 380 + i * 48, 180), fill=mau)
    for i in range(16):                                                              # thang xam
        v = round(i * 255 / 15)
        d.rectangle((i * 40, 300, i * 40 + 40, 360), fill=(v, v, v))
    im.save(ra, quality=92)
    return ra


def bang(out: Path, nguon: Path | None) -> None:
    ds = [tim_lut(k) for k in cong_thuc()]
    with tempfile.TemporaryDirectory() as td:
        src = nguon or anh_thu(Path(td) / "goc.jpg")
        o = []
        for p in [None, *ds]:
            ra = Path(td) / f"{p.stem if p else '_goc'}.png"
            if p:
                subprocess.run(lenh(Path(src), ra, p, 1.0), check=True)
            else:
                Image.open(src).convert("RGB").save(ra)
            o.append((p.stem if p else "GỐC", Image.open(ra).convert("RGB").resize((320, 180))))
        cot = 5
        hang = -(-len(o) // cot)
        tam = Image.new("RGB", (cot * 330 + 10, hang * 215 + 10), (24, 24, 24))
        d = ImageDraw.Draw(tam)
        try:
            f = ImageFont.truetype("arial.ttf", 18)
        except OSError:
            f = ImageFont.load_default()
        for i, (ten, im) in enumerate(o):
            x, y = 10 + (i % cot) * 330, 10 + (i // cot) * 215
            tam.paste(im, (x, y))
            d.text((x + 4, y + 184), ten, fill=(255, 255, 255), font=f)
        out.parent.mkdir(parents=True, exist_ok=True)
        tam.save(out, quality=88)
    print(f"-> {out} ({len(o) - 1} LUT)")


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vao", nargs="?", type=Path)
    ap.add_argument("ra", nargs="?", type=Path)
    ap.add_argument("--lut")
    ap.add_argument("--manh", type=float, default=1.0)
    ap.add_argument("--xem", action="store_true", help="chi in lenh, khong chay")
    ap.add_argument("--ds", action="store_true")
    ap.add_argument("--tao", action="store_true")
    ap.add_argument("--bang", type=Path)
    ap.add_argument("--nguon", type=Path)
    a = ap.parse_args(argv)
    if a.tao:
        print(f"-> {len(tao())} LUT trong {GOC}")
        return 0
    if a.ds:
        ct = cong_thuc()
        for k, v in ct.items():
            print(f"{k:16} {v['n']}")
        return 0
    if a.bang:
        bang(a.bang, a.nguon)
        return 0
    if not (a.vao and a.ra and a.lut):
        ap.error("can vao, ra va --lut (hoac --ds / --tao / --bang)")
    if not 0 <= a.manh <= 1:
        ap.error("--manh tu 0 den 1")
    if not a.vao.exists():
        ap.error(f"khong thay {a.vao}")
    if a.ra.resolve() == a.vao.resolve():
        ap.error("khong ghi de file vao")
    c = lenh(a.vao, a.ra, tim_lut(a.lut), a.manh)
    if a.xem:
        print(subprocess.list2cmdline(c))
        return 0
    subprocess.run(c, check=True)
    print(f"-> {a.ra}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
