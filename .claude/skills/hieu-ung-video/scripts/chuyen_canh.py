"""Chuyen canh giua nhieu clip (27 kieu, ffmpeg xfade co san, khong can cai them), co the kem tieng dong luc chuyen.

    python skills/hieu-ung-video/scripts/chuyen_canh.py --ds
    python skills/hieu-ung-video/scripts/chuyen_canh.py ra.mp4 a.mp4 b.mp4 c.mp4 --kieu mo --xem
    python skills/hieu-ung-video/scripts/chuyen_canh.py ra.mp4 a.mp4 b.mp4 --kieu day-trai --dai 0.4 --tieng whoosh
    python skills/hieu-ung-video/scripts/chuyen_canh.py ra.mp4 a.mp4 b.mp4 c.mp4 --kieu-tung mo phong-to
    python skills/hieu-ung-video/scripts/chuyen_canh.py --bang bang.jpg [--nguon a.mp4 b.mp4]

Chuan hoa moi clip theo clip dau (khung, fps, tieng 48 kHz stereo; clip khong co tieng thi bu im lang).
ffmpeg -threads 2, x264 faster, mot lan render (khong ma hoa hai lan). Khong ghi de file vao.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

# ten: (xfade, nhom, mo ta)
KIEU: dict[str, tuple[str, str, str]] = {
    "hoa-tan": ("dissolve", "co-ban", "hoa tan kieu hat lom dom (khong muot)"),
    "mo": ("fade", "co-ban", "mo cheo muot (mac dinh, hop ban tin)"),
    "mo-qua-den": ("fadeblack", "co-ban", "toi ve den roi sang"),
    "chop-trang": ("fadewhite", "co-ban", "loe trang"),
    "mo-nhanh": ("fadefast", "co-ban", "mo cheo nhanh"),
    "mo-xam": ("fadegrays", "co-ban", "nhat mau roi sang canh moi"),
    "day-trai": ("slideleft", "truot", "canh moi day canh cu sang trai"),
    "day-phai": ("slideright", "truot", "day sang phai"),
    "day-len": ("slideup", "truot", "day len"),
    "day-xuong": ("slidedown", "truot", "day xuong"),
    "phu-trai": ("coverleft", "truot", "canh moi truot de len"),
    "lo-trai": ("revealleft", "truot", "canh cu truot di lo canh moi"),
    "quet-trai": ("wipeleft", "xoa", "quet ngang sang trai"),
    "quet-phai": ("wiperight", "xoa", "quet ngang sang phai"),
    "quet-cheo": ("diagbr", "xoa", "quet cheo tu goc"),
    "mem-trai": ("smoothleft", "xoa", "quet mem sang trai"),
    "gio-ngang": ("hlwind", "xoa", "quet loang nhu gio"),
    "tron-mo": ("circleopen", "hinh", "vong tron mo ra"),
    "tron-dong": ("circleclose", "hinh", "vong tron khep lai"),
    "mo-doc": ("vertopen", "hinh", "mo cua doc"),
    "mo-ngang": ("horzopen", "hinh", "mo cua ngang"),
    "kim-dong-ho": ("radial", "hinh", "quet tron nhu kim dong ho"),
    "phong-to": ("zoomin", "hieu-ung", "phong vao canh moi"),
    "vo-hat": ("pixelize", "hieu-ung", "vo hat pixel"),
    "nhoe-ngang": ("hblur", "hieu-ung", "nhoe ngang"),
    "lat-lat": ("hlslice", "hieu-ung", "cat lat ngang"),
    "ep-ngang": ("squeezeh", "hieu-ung", "ep ngang"),
}
NHOM = {"co-ban": "Co ban", "truot": "Truot", "xoa": "Xoa", "hinh": "Hinh", "hieu-ung": "Hieu ung"}
TIENG = ["whoosh", "whoosh-nhanh", "bung_tay", "chup_anh", "lat_trang", "glitch", "ding"]
SFX = Path(__file__).resolve().parents[2] / "motion-graphics-tan" / "scripts"


def xfade_co() -> set[str]:
    """Ten transition xfade ma ffmpeg tren may ho tro (chi tuy chon transition co hang hang so `ten  so  ..FV`)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-h", "filter=xfade"], capture_output=True, text=True, check=False)
    return set(re.findall(r"^\s+(\w+)\s+-?\d+\s+\.\.F", r.stdout, re.M))


def do(f: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration",
                        "-of", "json", str(f)], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a, b = v["r_frame_rate"].split("/")
    return {"W": int(v["width"]) // 2 * 2, "H": int(v["height"]) // 2 * 2, "fps": round(float(a) / float(b), 3),
            "T": float(j["format"]["duration"]), "tieng": any(s["codec_type"] == "audio" for s in j["streams"])}


def moc(Ts: list[float], d: float) -> list[float]:
    """Diem bat dau moi lan chuyen (giay tren video ra)."""
    ra, cong = [], Ts[0]
    for T in Ts[1:]:
        ra.append(round(cong - d, 3))
        cong += T - d
    return ra


def bo_loc(ms: list[dict], kieu: list[str], d: float, them_tieng: bool) -> str:
    W, H, F = ms[0]["W"], ms[0]["H"], ms[0]["fps"]
    loc = []
    for i, m in enumerate(ms):
        loc.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black,"
                   f"setsar=1,fps={F:g},format=yuv420p,settb=AVTB[v{i}]")
        if m["tieng"]:
            loc.append(f"[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:{m['T']:g},asetpts=PTS-STARTPTS[a{i}]")
        else:
            loc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{m['T']:g},aformat=sample_fmts=fltp[a{i}]")
    offs = moc([m["T"] for m in ms], d)
    tv, ta = "v0", "a0"
    for k, off in enumerate(offs, 1):
        x = KIEU[kieu[k - 1]][0]
        loc.append(f"[{tv}][v{k}]xfade=transition={x}:duration={d:g}:offset={off:g}[x{k}]")
        loc.append(f"[{ta}][a{k}]acrossfade=d={d:g}:c1=tri:c2=tri[c{k}]")
        tv, ta = f"x{k}", f"c{k}"
    if them_tieng:
        loc.append(f"[{ta}][{len(ms)}:a]amix=inputs=2:duration=first:normalize=0[am]")
        ta = "am"
    loc.append(f"[{tv}]null[v]")
    loc.append(f"[{ta}]anull[a]")
    return ";".join(loc)


def tao_tieng(offs: list[float], d: float, tong: float, ten: str, wav: Path) -> None:
    sys.path.insert(0, str(SFX))
    import tieng_them
    from sfx.mix import Mix
    from sfx.synth import whoosh
    random.seed(7)
    mix = Mix(tong, seed=7)
    for i, t in enumerate(offs):
        pan = -0.3 if i % 2 == 0 else 0.3
        if ten == "whoosh":
            mix.put(max(0, t - 0.1), whoosh(d + 0.2, 300, 3000, peak=0.6), 0.3, pan)
        elif ten == "whoosh-nhanh":
            mix.put(max(0, t - 0.05), whoosh(max(0.25, d * 0.7), 500, 4500, peak=0.75), 0.3, pan)
        else:
            mix.put(t + d * 0.4, tieng_them.tao(ten), 0.25, pan)
    mix.master(target_lufs=-20.0, fade_out=0.05)
    mix.write(str(wav))


def lenh(ra: Path, vao: list[Path], kieu: list[str], d: float, ms: list[dict], wav: Path | None) -> list[str]:
    c = ["ffmpeg", "-v", "error", "-y", "-threads", "2"]
    for f in vao:
        c += ["-i", str(f)]
    if wav:
        c += ["-i", str(wav)]
    return c + ["-filter_complex", bo_loc(ms, kieu, d, wav is not None), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "faster",
                "-crf", "18", "-threads", "2", "-c:a", "aac", "-b:a", "192k", str(ra)]


def kiem(vao: list[Path], ra: Path, kieu: list[str], d: float, ms: list[dict]) -> str | None:
    if len(vao) < 2:
        return "can it nhat 2 clip"
    if ra.resolve() in {f.resolve() for f in vao}:
        return "khong ghi de file vao: chon ten file ra khac"
    if len(kieu) != len(vao) - 1:
        return f"--kieu-tung can {len(vao) - 1} kieu (so lan chuyen), co {len(kieu)}"
    for i, m in enumerate(ms):
        can = d * (1 if i in (0, len(ms) - 1) else 2) + 0.1
        if m["T"] < can:
            return f"clip {vao[i].name} {m['T']:.2f}s qua ngan cho chuyen canh {d:g}s (can >= {can:.2f}s)"
    return None


def bang(out: Path, nguon: list[Path] | None) -> None:
    co = xfade_co()
    with tempfile.TemporaryDirectory(prefix="cc-") as t:
        tam = Path(t)
        ab = [tam / "a.mp4", tam / "b.mp4"]
        for i, f in enumerate(ab):
            vao = ["-i", str(nguon[i])] if nguon else ["-f", "lavfi", "-i", ["testsrc2=s=320x180:r=25:d=1.6", "smptebars=s=320x180:r=25:d=1.6"][i]]
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", *vao, "-t", "1.6", "-vf", "scale=320:180:force_original_aspect_ratio=increase,crop=320:180",
                            "-an", "-c:v", "libx264", "-preset", "ultrafast", str(f)], check=True)
        ms = [do(f) for f in ab]
        hang, bo = [], []
        for k, (x, _, _) in KIEU.items():
            if x not in co:
                bo.append(k)
                continue
            ra = tam / f"{k}.mp4"
            subprocess.run(lenh(ra, ab, [k], 0.8, ms, None), check=True)
            anh = []
            for i, s in enumerate((0.96, 1.2, 1.44)):
                a = tam / f"{k}-{i}.png"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s:g}", "-i", str(ra), "-frames:v", "1", str(a)], check=True)
                anh.append(a)
            h = tam / f"h-{k}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", *sum((["-i", str(a)] for a in anh), []), "-filter_complex",
                            "[0][1][2]hstack=inputs=3,pad=iw+8:ih+8:4:4:white", str(h)], check=True)
            hang.append(h)
        cot = 3
        while len(hang) % cot:
            hang.append(hang[-1])
        luoi = "|".join(f"{'+'.join(['w0'] * (i % cot)) or '0'}_{'+'.join(['h0'] * (i // cot)) or '0'}" for i in range(len(hang)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", *sum((["-i", str(h)] for h in hang), []), "-filter_complex",
                        f"xstack=inputs={len(hang)}:layout={luoi}:fill=white", str(out)], check=True)
    print("thu tu (trai->phai, tren->duoi):", ", ".join(k for k in KIEU if k not in bo))
    if bo:
        print("ffmpeg tren may khong co:", ", ".join(bo))
    print("->", out)


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ra", nargs="?", type=Path, help="file ra")
    ap.add_argument("vao", nargs="*", type=Path, help="cac clip theo thu tu")
    ap.add_argument("--kieu", default="mo", help="mot kieu cho moi lan chuyen")
    ap.add_argument("--kieu-tung", nargs="+", help="moi lan chuyen mot kieu (so kieu = so clip - 1)")
    ap.add_argument("--dai", type=float, default=0.6, help="do dai chuyen canh (giay): trang trong 0,6-1,0; mang xa hoi 0,25-0,4")
    ap.add_argument("--tieng", choices=TIENG, help="them tieng dong dung luc chuyen")
    ap.add_argument("--xem", action="store_true", help="chay kho: in lenh, khong ghi")
    ap.add_argument("--ds", action="store_true")
    ap.add_argument("--bang", type=Path, help="anh bang xem truoc moi kieu")
    ap.add_argument("--nguon", nargs=2, type=Path, help="--bang: 2 clip that thay cho clip thu")
    a = ap.parse_args(argv)
    if a.ds:
        for n, ten in NHOM.items():
            print(f"{ten:9} " + ", ".join(k for k, v in KIEU.items() if v[1] == n))
        return 0
    if a.bang:
        if a.xem:
            print(f"SE LAM (chua chay): bang {len(KIEU)} kieu -> {a.bang}")
            return 0
        bang(a.bang, a.nguon)
        return 0
    kieu = a.kieu_tung or ([a.kieu] * max(1, len(a.vao) - 1))
    la = [k for k in kieu if k not in KIEU]
    if la:
        print("khong co kieu:", ", ".join(la), "(xem --ds)")
        return 2
    if not a.ra or not a.vao:
        ap.error("can: file ra + it nhat 2 clip (hoac --ds / --bang)")
    ms = [do(f) for f in a.vao]
    loi = kiem(a.vao, a.ra, kieu, a.dai, ms)
    if loi:
        print(loi)
        return 2
    offs = moc([m["T"] for m in ms], a.dai)
    tong = round(sum(m["T"] for m in ms) - a.dai * len(offs), 3)
    wav = a.ra.with_name(a.ra.stem + ".tieng-chuyen.wav") if a.tieng else None
    c = lenh(a.ra, a.vao, kieu, a.dai, ms, wav)
    print(f"{len(a.vao)} clip, {len(offs)} lan chuyen luc {', '.join(f'{t:g}s' for t in offs)}; dai {tong:g}s")
    if a.xem:
        print("SE LAM (chua chay):", subprocess.list2cmdline(c))
        return 0
    if wav:
        tao_tieng(offs, a.dai, tong, a.tieng, wav)
    try:
        subprocess.run(c, check=True)
    finally:
        if wav:
            wav.unlink(missing_ok=True)
    print("->", a.ra)
    return 0


if __name__ == "__main__":
    sys.exit(main())
