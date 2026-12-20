"""Dat sticker emoji dong len video (ffmpeg, chay nhe): 64 emoji Fluent 3D (MIT), 6 kieu chuyen dong.

    python skills/hieu-ung-video/scripts/sticker.py --ds [--nhom tin-tuc]
    python skills/hieu-ung-video/scripts/sticker.py vao.mp4 ra.mp4 --dan like,0.85,0.25,180,1.0,3.5,bat
    python skills/hieu-ung-video/scripts/sticker.py vao.mp4 ra.mp4 --dan phao-giay,0.5,0.4,220,0,2,nay --dan tim-do,0.2,0.7,140,1,4,troi --xem
    python skills/hieu-ung-video/scripts/sticker.py --bang bang.jpg          # bang 64 emoji (anh tinh)

--dan id,x,y,co,bat_dau,ket_thuc,kieu   x,y: tam sticker theo ti le khung (0..1); co: px canh dai; giay; kieu:
  bat  (bat vao co nay qua)  nay (nhun len xuong)  troi (troi nhe)  lac (lac qua lai)  xoay (xoay tron)  tinh (dung yen)
Moi kieu tu mo ra 0,2 s cuoi. Khong ghi de file vao; ffmpeg -threads 2, x264 faster.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

GOC = Path(__file__).resolve().parents[1] / "assets" / "sticker"
KIEU = {
    "bat": "bật vào, phóng to vượt mức rồi về (0,35 s)",
    "nay": "nhún lên xuống đều",
    "troi": "trôi nhẹ lên xuống",
    "lac": "lắc qua lại quanh tâm",
    "xoay": "xoay tròn chậm",
    "tinh": "đứng yên, chỉ mờ vào ra",
}
BAT = 0.35
CO_TOI_DA = 320          # anh goc 256 px: phong qua 320 se nhoe


def danh_sach() -> dict[str, dict]:
    d = json.loads((GOC / "danh-sach.json").read_text(encoding="utf-8"))
    return {k: v for k, v in d.items() if not k.startswith("_")}


DS = danh_sach()


@dataclass
class Dan:
    id: str
    x: float
    y: float
    co: int
    bd: float
    kt: float
    kieu: str

    @classmethod
    def doc(cls, s: str) -> Dan:
        p = [x.strip() for x in s.split(",")]
        if len(p) != 7:
            raise ValueError(f"--dan can 7 phan id,x,y,co,bat_dau,ket_thuc,kieu: {s!r}")
        d = cls(p[0], float(p[1]), float(p[2]), int(p[3]), float(p[4]), float(p[5]), p[6])
        if d.id not in DS:
            raise ValueError(f"khong co sticker '{d.id}' (xem --ds)")
        if d.kieu not in KIEU:
            raise ValueError(f"kieu '{d.kieu}' khong co; chon: {', '.join(KIEU)}")
        if not (0 <= d.x <= 1 and 0 <= d.y <= 1):
            raise ValueError("x, y phai trong 0..1")
        if not 24 <= d.co <= CO_TOI_DA:
            raise ValueError(f"co tu 24 den {CO_TOI_DA} px")
        if d.kt - d.bd < 0.5:
            raise ValueError("sticker phai hien it nhat 0,5 s")
        return d

    @property
    def anh(self) -> Path:
        return GOC / "fluent" / f"{self.id}.png"


def nhanh(d: Dan, i: int, vao: str, ra: str) -> str:
    """Chuoi filter cho mot sticker: input [i+1:v] dat len [vao] ra [ra]."""
    bd, kt, co = d.bd, d.kt, d.co
    f = [f"[{i + 1}:v]format=rgba"]
    if d.kieu == "bat":   # back.out: 0 -> 1.1 -> 1 trong BAT giay
        u = f"clip((t-{bd})/{BAT},0,1)"
        s = f"(1+2.70158*pow({u}-1,3)+1.70158*pow({u}-1,2))"
        # khung ra co dinh (pad): ffmpeg moi bao loi khi overlay nhan anh doi kich thuoc tung khung
        hop = int(co * 1.12) + 2
        f.append(f"scale=w='max(2,{co}*{s})':h='max(2,{co}*{s})':force_original_aspect_ratio=decrease:eval=frame")
        f.append(f"pad=w={hop}:h={hop}:x='(ow-iw)/2':y='(oh-ih)/2':color=black@0:eval=frame")
    else:
        f.append(f"scale={co}:-1")
    if d.kieu in ("lac", "xoay"):
        a = f"0.22*sin(2*PI*1.6*(t-{bd}))" if d.kieu == "lac" else f"2*PI*(t-{bd})/2.4"
        f.append(f"rotate=a='{a}':c=none:ow='hypot(iw,ih)':oh='hypot(iw,ih)'")
    f.append(f"fade=t=in:st={bd}:d=0.15:alpha=1,fade=t=out:st={max(bd, kt - 0.2):.3f}:d=0.2:alpha=1")
    dy = {"nay": f"-{co * 0.12:.1f}*abs(sin(2*PI*1.2*(t-{bd})))",
          "troi": f"-{co * 0.06:.1f}*sin(2*PI*(t-{bd})/2.2)"}.get(d.kieu, "")
    st = f"[s{i}]"
    return (",".join(f) + st + f";[{vao}]{st}overlay=x='W*{d.x}-w/2':y='H*{d.y}-h/2{dy}'"
            f":eval=frame:shortest=1:enable='between(t,{bd},{kt})'[{ra}]")


def lenh(vao: Path, ra: Path, ds: list[Dan]) -> list[str]:
    c = ["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(vao)]
    for d in ds:
        c += ["-loop", "1", "-i", str(d.anh)]
    loc = ";".join(nhanh(d, i, "0:v" if i == 0 else f"v{i}", "vout" if i == len(ds) - 1 else f"v{i + 1}")
                   for i, d in enumerate(ds))
    return c + ["-filter_complex", loc, "-map", "[vout]", "-map", "0:a?", "-c:v", "libx264", "-preset", "faster",
                "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(ra)]


def bang(out: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont
    o = 150
    cot = 8
    hang = -(-len(DS) // cot)
    tam = Image.new("RGB", (cot * o, hang * (o + 26)), (236, 232, 224))
    d = ImageDraw.Draw(tam)
    try:
        f = ImageFont.truetype("arial.ttf", 15)
    except OSError:
        f = ImageFont.load_default()
    for i, k in enumerate(DS):
        im = Image.open(GOC / "fluent" / f"{k}.png").convert("RGBA")
        im.thumbnail((o - 30, o - 30), Image.LANCZOS)
        x, y = (i % cot) * o, (i // cot) * (o + 26)
        tam.paste(im, (x + (o - im.width) // 2, y + 10), im)
        d.text((x + o // 2, y + o + 4), k, fill=(40, 40, 40), font=f, anchor="mt")
    out.parent.mkdir(parents=True, exist_ok=True)
    tam.save(out, quality=88)
    print(f"-> {out} ({len(DS)} sticker)")


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vao", nargs="?", type=Path)
    ap.add_argument("ra", nargs="?", type=Path)
    ap.add_argument("--dan", action="append", default=[], help="id,x,y,co,bat_dau,ket_thuc,kieu (lap lai duoc)")
    ap.add_argument("--xem", action="store_true", help="chi in lenh, khong chay")
    ap.add_argument("--ds", action="store_true")
    ap.add_argument("--nhom")
    ap.add_argument("--bang", type=Path)
    a = ap.parse_args(argv)
    if a.ds:
        for k, v in DS.items():
            if not a.nhom or v["nhom"] == a.nhom:
                print(f"{k:18} {v['nhom']:11} {v['n']}")
        print("Kieu:", ", ".join(f"{k} ({v})" for k, v in KIEU.items()))
        return 0
    if a.bang:
        bang(a.bang)
        return 0
    if not (a.vao and a.ra and a.dan):
        ap.error("can vao, ra va it nhat mot --dan (hoac --ds / --bang)")
    if not a.vao.exists():
        ap.error(f"khong thay {a.vao}")
    if a.ra.resolve() == a.vao.resolve():
        ap.error("khong ghi de file vao")
    try:
        ds = [Dan.doc(s) for s in a.dan]
    except ValueError as e:
        ap.error(str(e))
    c = lenh(a.vao, a.ra, ds)
    if a.xem:
        print(subprocess.list2cmdline(c))
        return 0
    subprocess.run(c, check=True)
    print(f"-> {a.ra}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
