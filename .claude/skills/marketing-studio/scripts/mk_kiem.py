#!/usr/bin/env python3
"""Kiem mot video xuat ra bang do dac that (ffprobe, ebur128, blackdetect) + bang 12 khung -> qc.md cham DAT/SUA/CHAN.

  python mk_kiem.py xuat/san-pham-9x16.mp4 --khung 9:16
  python mk_kiem.py phim.mp4 --khung 16:9 --lufs -23        # ban phat song (dai dung kenh/scripts/kiem_phat_song.py)

Ghi canh video: <ten>-qc.md va <ten>-bang.jpg (bang khung - PHAI mo ra xem). Thoat 1 neu co CHAN.
Khong tin loi script dung: do lai tu file that ("bao loi to khi ban render noi doi").
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

KICH_THUOC = {"9:16": (1080, 1920), "1:1": (1080, 1080), "16:9": (1920, 1080), "4:5": (1080, 1350)}


def cham(do: dict, khung: str, lufs: float) -> list[tuple[str, str, str]]:
    """Tra ve [(muc, gia tri, DAT|SUA|CHAN)]. Tach rieng de test duoc khong can video."""
    kq = []
    w, h = KICH_THUOC[khung]
    kq.append(("Khung hinh", f"{do.get('w')}x{do.get('h')} (can {w}x{h})", "DAT" if (do.get("w"), do.get("h")) == (w, h) else "CHAN"))
    kq.append(("fps / thoi luong", f"{do.get('fps', 0):.2f} / {do.get('dai', 0):.1f} s",
               "DAT" if do.get("fps", 0) > 0 and do.get("dai", 0) > 0 else "CHAN"))
    if not do.get("co_tieng"):
        kq.append(("Tieng", "khong co luong tieng", "CHAN"))
        return kq + [("Khung den", _den(do), _muc_den(do))]
    i, tp = do.get("I"), do.get("TP")
    if i is None or i < -40:
        kq.append(("Tieng", f"cam (I = {i})", "CHAN"))
    else:
        lech = abs(i - lufs)
        kq.append(("Do to", f"{i:.1f} LUFS (muc tieu {lufs:g})", "DAT" if lech <= 1 else "SUA" if lech <= 3 else "CHAN"))
    if tp is not None:
        kq.append(("Dinh that", f"{tp:.1f} dBTP", "DAT" if tp <= -1 else "SUA" if tp <= 0 else "CHAN"))
    kq.append(("Khung den", _den(do), _muc_den(do)))
    return kq


def _den(do: dict) -> str:
    d = do.get("den", [])
    return "khong co" if not d else ", ".join(f"{a:.1f}-{b:.1f}s" for a, b in d)


def _muc_den(do: dict) -> str:
    dai = do.get("dai", 0)
    giua = [(a, b) for a, b in do.get("den", []) if a > 0.3 and b < dai - 0.3]  # bo qua mo dau/cuoi
    if any(b - a > 0.5 for a, b in giua):
        return "CHAN"
    return "SUA" if giua else "DAT"


def do_dac(p: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration",
                        "-of", "json", str(p)], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    a, b = (v.get("r_frame_rate") or "0/1").split("/")
    do = {"w": v.get("width"), "h": v.get("height"), "fps": float(a) / float(b or 1), "dai": float(j["format"].get("duration", 0)),
          "co_tieng": any(s["codec_type"] == "audio" for s in j["streams"])}
    if do["co_tieng"]:
        e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-threads", "2", "-i", str(p), "-vn", "-af", "ebur128=peak=true",
                            "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
        tom = e[e.rfind("Summary:"):]
        mi, mp = re.search(r"I:\s*(-?[\d.]+) LUFS", tom), re.search(r"Peak:\s*(-?[\d.]+|-inf) dBFS", tom)
        do["I"] = float(mi.group(1)) if mi else None
        do["TP"] = float(mp.group(1)) if mp and mp.group(1) != "-inf" else None
    bd = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-threads", "2", "-i", str(p), "-an", "-vf",
                         "scale=320:-2,blackdetect=d=0.2:pix_th=0.08", "-f", "null", "-"],
                        capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    do["den"] = [(float(x), float(y)) for x, y in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bd)]
    return do


def bang_khung(p: Path, dai: float, ra: Path) -> None:
    n = 12
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(p), "-vf",
                    f"fps={n}/{max(dai, 0.1):.3f},scale=360:-2,tile=6x2", "-frames:v", "1", str(ra)], check=False)


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", type=Path)
    ap.add_argument("--khung", default="9:16", choices=list(KICH_THUOC))
    ap.add_argument("--lufs", type=float, default=-14.0)
    a = ap.parse_args()
    if not a.video.is_file():
        ap.error(f"khong thay {a.video}")
    do = do_dac(a.video)
    kq = cham(do, a.khung, a.lufs)
    anh = a.video.with_name(a.video.stem + "-bang.jpg")
    bang_khung(a.video, do["dai"], anh)
    tong = "CHAN" if any(m == "CHAN" for *_, m in kq) else "SUA" if any(m == "SUA" for *_, m in kq) else "DAT"
    dong = [f"# Kiem tra: {a.video.name}", "", f"**Ket luan: {tong}**", "", "| Muc | Do duoc | Cham |", "|---|---|---|"]
    dong += [f"| {m} | {g} | {c} |" for m, g, c in kq]
    dong += ["", f"Bang khung: `{anh.name}` — mo ra xem: chu trong vung an toan, khong lo watermark, khong khung loi.", ""]
    qc = a.video.with_name(a.video.stem + "-qc.md")
    qc.write_text("\n".join(dong), encoding="utf-8")
    for m, g, c in kq:
        print(f"{c:<4}  {m:<16} {g}")
    print(f"KET LUAN: {tong}  ->  {qc}")
    return 1 if tong == "CHAN" else 0


if __name__ == "__main__":
    sys.exit(main())
