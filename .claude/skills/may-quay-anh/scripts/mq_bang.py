#!/usr/bin/env python3
"""Bang xem thu ca 8 kieu may quay tren mot anh: moi kieu mot hang 3 khung (dau / giua / cuoi) -> chon kieu roi moi render.

  python mq_bang.py anh.jpg --xem     # chay thu
  python mq_bang.py anh.jpg           # ra <anh>-bang-may-quay.jpg canh anh (khong render video, chi chup khung)

Tach lop mot lan (Docker), moi kieu chup 3 khung bang HyperFrames snapshot - nhe hon render video nhieu.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mq_dung  # noqa: E402


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("anh", type=Path)
    ap.add_argument("--giay", type=float, default=5.0)
    ap.add_argument("--khung", default="16:9", choices=list(mq_dung.KHUNG))
    ap.add_argument("--xem", action="store_true")
    a = ap.parse_args()
    if not a.anh.is_file():
        ap.error(f"khong thay anh {a.anh}")
    goc = a.anh.parent / f"{a.anh.stem}.mq"
    ra = a.anh.parent / f"{a.anh.stem}-bang-may-quay.jpg"
    lop = mq_dung.tach(a.anh, goc, a.xem)
    if a.xem:
        print(f"[se chup] {len(mq_dung.KIEU)} kieu x 3 khung -> {ra}. Chay thu xong, chua ghi gi.")
        return 0
    moc = [0.05, a.giay * 0.6, a.giay - 0.05]
    hang = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tam:
        for i, kieu in enumerate(mq_dung.KIEU):
            noi = mq_dung.du_an(lop, goc / f"bang-{kieu}", kieu, a.khung, a.giay, [], nhan=f"{i + 1}. {kieu} — {mq_dung.KIEU[kieu]['ten'].split(' — ')[0]}")
            o = Path(tam) / kieu
            r = mq_dung.npx("snapshot", "--at", ",".join(f"{t:.2f}" for t in moc), "--no-end", "--output", str(o), cwd=noi)
            anh = sorted(o.rglob("*.png"))
            if r.returncode or len(anh) < 3:
                print(f"{kieu}: chup loi {r.stderr[-200:]}")
                continue
            h = Path(tam) / f"h{i}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", *sum([["-i", str(p)] for p in anh[:3]], []),
                            "-filter_complex", "[0]scale=640:-2[a];[1]scale=640:-2[b];[2]scale=640:-2[c];[a][b][c]hstack=3",
                            "-frames:v", "1", str(h)], check=True)
            hang.append(h)
            print(f"{i + 1}/{len(mq_dung.KIEU)} {kieu}")
        if not hang:
            raise SystemExit("khong chup duoc kieu nao")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", *sum([["-i", str(h)] for h in hang], []),
                        "-filter_complex", "".join(f"[{i}]" for i in range(len(hang))) + f"vstack={len(hang)}",
                        "-q:v", "3", str(ra)], check=True)
    print("XONG:", ra, "— moi hang: dau / giua / cuoi. Render kieu da chon: python mq_dung.py anh --kieu <ten>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
