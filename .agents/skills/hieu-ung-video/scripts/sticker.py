"""Dat sticker emoji len video (ffmpeg, chay nhe): 64 emoji Fluent 3D (MIT) + 44 emoji tu chuyen dong
Google Noto (CC BY 4.0, id 'dong-<ten>', phai ghi nguon), 6 kieu chuyen dong.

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


def danh_sach(ten: str = "danh-sach.json") -> dict[str, dict]:
    d = json.loads((GOC / ten).read_text(encoding="utf-8"))
    return {k: v for k, v in d.items() if not k.startswith("_")}


DS = danh_sach()
DONG = danh_sach("noto-dong.json")          # emoji dong Google Noto (CC BY 4.0), dung voi id 'dong-<ten>'
GHI_NGUON = json.loads((GOC / "noto-dong.json").read_text(encoding="utf-8"))["_nguon"]["ghi_nguon"]
NOTO = GOC / "noto"
FPS_DONG = 25


def thoi_luong_webp(p: Path) -> list[int]:
    """Thoi luong (ms) tung khung cua WebP dong, doc thang chunk ANMF (Pillow 12 khong tra duration)."""
    b = p.read_bytes()
    if b[:4] != b"RIFF" or b[8:12] != b"WEBP":
        raise ValueError(f"{p.name} khong phai WebP")
    ra, i = [], 12
    while i + 8 <= len(b):
        ten, n = b[i:i + 4], int.from_bytes(b[i + 4:i + 8], "little")
        if ten == b"ANMF":
            ra.append(int.from_bytes(b[i + 20:i + 23], "little"))
        i += 8 + n + (n & 1)
    return ra


def tach_khung(webp: Path, thu_muc: Path, fps: int = FPS_DONG, canh: int = CO_TOI_DA) -> int:
    """WebP dong -> chuoi PNG deu nhip fps (lay khung dang hien tai moi moc thoi gian). Tra so khung."""
    from PIL import Image
    tl = thoi_luong_webp(webp)
    if len(tl) < 2 or sum(tl) <= 0:
        raise ValueError(f"{webp.name} khong phai anh dong")
    im = Image.open(webp)
    if im.n_frames != len(tl):
        raise ValueError(f"{webp.name}: {im.n_frames} khung nhung {len(tl)} thoi luong")
    moc = [sum(tl[:k + 1]) for k in range(len(tl))]
    n = max(1, round(sum(tl) * fps / 1000))
    thu_muc.mkdir(parents=True, exist_ok=True)
    for f in thu_muc.glob("*.png"):
        f.unlink()
    k = 0
    for j in range(n):
        t = j * 1000 / fps
        while k < len(moc) - 1 and t >= moc[k]:
            k += 1
        im.seek(k)
        f = im.convert("RGBA")
        f.thumbnail((canh, canh), Image.LANCZOS)
        f.save(thu_muc / f"{j:03d}.png")
    return n


def khung_dong(ten: str) -> Path:
    """Thu muc khung PNG cua emoji dong (tach mot lan, luu cache trong noto/.khung/)."""
    webp = NOTO / f"{ten}.webp"
    if not webp.exists():
        raise ValueError(f"chua tai emoji dong '{ten}': chay python skills/hieu-ung-video/scripts/tai_sticker.py --noto")
    tm = NOTO / ".khung" / ten
    dau = tm / "nguon.txt"
    ky = f"{webp.stat().st_size}:{FPS_DONG}:{CO_TOI_DA}"
    if not (dau.exists() and dau.read_text() == ky):
        tach_khung(webp, tm)
        dau.write_text(ky)
    return tm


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
        if d.id not in DS and not (d.id.startswith("dong-") and d.id[5:] in DONG):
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
    def dong(self) -> bool:
        return self.id.startswith("dong-")

    @property
    def anh(self) -> Path:
        return GOC / "fluent" / f"{self.id}.png"

    def dau_vao(self, tach: bool = True) -> list[str]:
        """Tham so -i cua sticker: PNG tinh lap lai, hoac chuoi khung emoji dong lap vong."""
        if not self.dong:
            return ["-loop", "1", "-i", str(self.anh)]
        tm = khung_dong(self.id[5:]) if tach else NOTO / ".khung" / self.id[5:]
        return ["-framerate", str(FPS_DONG), "-loop", "1", "-i", str(tm / "%03d.png")]


def nhanh(d: Dan, i: int, vao: str, ra: str) -> str:
    """Chuoi filter cho mot sticker: input [i+1:v] dat len [vao] ra [ra]."""
    bd, kt, co = d.bd, d.kt, d.co
    f = [f"[{i + 1}:v]format=rgba"]
    if d.dong:   # emoji dong bat dau tu khung dau dung luc hien len, khong chay tu giay 0 cua video
        f.append(f"setpts=PTS-STARTPTS+{bd}/TB")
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


def lenh(vao: Path, ra: Path, ds: list[Dan], tach: bool = True) -> list[str]:
    c = ["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(vao)]
    for d in ds:
        c += d.dau_vao(tach)
    loc = ";".join(nhanh(d, i, "0:v" if i == 0 else f"v{i}", "vout" if i == len(ds) - 1 else f"v{i + 1}")
                   for i, d in enumerate(ds))
    return c + ["-filter_complex", loc, "-map", "[vout]", "-map", "0:a?", "-c:v", "libx264", "-preset", "faster",
                "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(ra)]


def bang(out: Path, dong: bool = False) -> None:
    """Bang xem truoc. dong=True: moi emoji dong 3 khung (dau, giua, 2/3) de thay no chuyen dong."""
    from PIL import Image, ImageDraw, ImageFont
    ds = DONG if dong else DS
    o, so = (110, 3) if dong else (150, 1)
    cot = 4 if dong else 8
    rong = o * so + 20
    hang = -(-len(ds) // cot)
    tam = Image.new("RGB", (cot * rong, hang * (o + 26)), (236, 232, 224))
    d = ImageDraw.Draw(tam)
    try:
        f = ImageFont.truetype("arial.ttf", 15)
    except OSError:
        f = ImageFont.load_default()
    for i, k in enumerate(ds):
        if dong:
            tm = khung_dong(k)
            ks = sorted(tm.glob("*.png"))
            anh = [ks[0], ks[len(ks) // 3], ks[2 * len(ks) // 3]]
        else:
            anh = [GOC / "fluent" / f"{k}.png"]
        x, y = (i % cot) * rong + 10, (i // cot) * (o + 26)
        for m, p in enumerate(anh):
            im = Image.open(p).convert("RGBA")
            im.thumbnail((o - 16, o - 16), Image.LANCZOS)
            tam.paste(im, (x + m * o + (o - im.width) // 2, y + 8), im)
        d.text((x + o * so // 2, y + o + 4), ("dong-" if dong else "") + k, fill=(40, 40, 40), font=f, anchor="mt")
    out.parent.mkdir(parents=True, exist_ok=True)
    tam.save(out, quality=86)
    print(f"-> {out} ({len(ds)} sticker)")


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
    ap.add_argument("--bang-dong", type=Path, help="bang 44 emoji dong (can tai truoc)")
    a = ap.parse_args(argv)
    if a.ds:
        for k, v in DS.items():
            if not a.nhom or v["nhom"] == a.nhom:
                print(f"{k:18} {v['nhom']:11} {v['n']}")
        print("-- Emoji dong (Google Noto, CC BY 4.0, phai ghi nguon) --")
        for k, v in DONG.items():
            if not a.nhom or v["nhom"] == a.nhom:
                print(f"{'dong-' + k:18} {v['nhom']:11} {v['n']}")
        print("Kieu:", ", ".join(f"{k} ({v})" for k, v in KIEU.items()))
        return 0
    if a.bang or a.bang_dong:
        bang(a.bang or a.bang_dong, dong=bool(a.bang_dong))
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
    try:
        c = lenh(a.vao, a.ra, ds, tach=not a.xem)
    except ValueError as e:
        ap.error(str(e))
    if a.xem:
        print(subprocess.list2cmdline(c))
    else:
        subprocess.run(c, check=True)
        print(f"-> {a.ra}")
    if any(d.dong for d in ds):
        print(f"NHO GHI NGUON trong video hoac phan mo ta: {GHI_NGUON}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
