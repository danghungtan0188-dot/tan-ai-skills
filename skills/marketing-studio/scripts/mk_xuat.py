#!/usr/bin/env python3
"""Xuat mot ban goc ra nhieu kho cho mang xa hoi: 9:16, 1:1, 16:9, tieng -14 LUFS (loudnorm 2 luot linear).

  python mk_xuat.py master.mp4 --xem                       # chay thu: in lenh se chay, khong ghi
  python mk_xuat.py master.mp4                             # ra xuat/<ten>-9x16.mp4, -1x1.mp4, -16x9.mp4
  python mk_xuat.py master.mp4 --khung 9:16,1:1 --lufs -14 --ra D:/du-an/xuat

Kho khac ti le ban goc: hinh goc dat giua nen mo cua chinh no (khong meo, khong cat chu).
Muon kho doc that su (chu to, bo cuc rieng) thi dung ban doc rieng - nen mo chi la ban phu.
Mot viec nang mot luc: ffmpeg -threads 2, xuat lan luot tung kho.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

KICH_THUOC = {"9:16": (1080, 1920), "1:1": (1080, 1080), "16:9": (1920, 1080), "4:5": (1080, 1350)}


def loc_khung(w: int, h: int) -> str:
    """Hinh goc vua khit giua khung w x h, phan thua la nen mo phong to cua chinh hinh do."""
    return (f"[0:v]split=2[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=28:2,eq=brightness=-0.06[nen];"
            f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease[hinh];[nen][hinh]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p[v]")


def loc_tieng(lufs: float, do: dict | None) -> str:
    if do is None:  # chay thu: chua do
        return f"loudnorm=I={lufs}:TP=-1.5:LRA=11:linear=true:measured_I=?:...,aresample=48000"
    return (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:linear=true:measured_I={do['input_i']}:measured_TP={do['input_tp']}:"
            f"measured_LRA={do['input_lra']}:measured_thresh={do['input_thresh']}:offset={do['target_offset']},aresample=48000")


def do_to(p: Path, lufs: float) -> dict:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-threads", "2", "-i", str(p), "-vn", "-af",
                        f"loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stderr
    return json.loads(r[r.rindex("{"):r.rindex("}") + 1])


def co_tieng(p: Path) -> bool:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=False)
    return bool(r.stdout.strip())


def lenh(src: Path, ra: Path, khung: str, lufs: float, do: dict | None, tieng: bool) -> list[str]:
    w, h = KICH_THUOC[khung]
    c = ["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(src), "-filter_complex", loc_khung(w, h), "-map", "[v]"]
    if tieng:
        c += ["-map", "0:a", "-af", loc_tieng(lufs, do), "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    c += ["-c:v", "libx264", "-preset", "faster", "-crf", "19", "-threads", "2", "-pix_fmt", "yuv420p",
          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(ra)]
    return c


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("goc", type=Path, help="ban goc (master) .mp4")
    ap.add_argument("--khung", default="9:16,1:1,16:9", help="cac kho, cach bang dau phay: " + ", ".join(KICH_THUOC))
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--ra", type=Path, help="thu muc xuat (mac dinh: xuat/ canh ban goc)")
    ap.add_argument("--xem", action="store_true", help="chay thu: in lenh, khong ghi file")
    a = ap.parse_args()
    if not a.goc.is_file():
        ap.error(f"khong thay {a.goc}")
    kho = [k.strip() for k in a.khung.split(",") if k.strip()]
    sai = [k for k in kho if k not in KICH_THUOC]
    if sai:
        ap.error(f"kho khong ho tro: {sai}")
    ra = a.ra or a.goc.parent / "xuat"
    tieng = co_tieng(a.goc)
    do = None if (a.xem or not tieng) else do_to(a.goc, a.lufs)
    if not a.xem:
        ra.mkdir(parents=True, exist_ok=True)
    for k in kho:
        dich = ra / f"{a.goc.stem}-{k.replace(':', 'x')}.mp4"
        c = lenh(a.goc, dich, k, a.lufs, do, tieng)
        if a.xem:
            print("[se chay]", " ".join(f'"{x}"' if " " in x else x for x in c))
            continue
        subprocess.run(c, check=True)
        print("xong", dich)
    srt = a.goc.with_suffix(".srt")
    if srt.is_file():
        print(("[se chep] " if a.xem else "chep ") + srt.name)
        if not a.xem:
            shutil.copy2(srt, ra / srt.name)
    if not tieng:
        print("CANH BAO: ban goc khong co tieng.")
    print("Chay thu xong, chua ghi gi." if a.xem else f"Xong -> {ra}. Kiem tung file bang mk_kiem.py.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
