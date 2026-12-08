"""Xuat bo 12 tieng dong them ra WAV (−14 LUFS, dinh ≤ −2 dBTP) + trang nghe-thu.html de nghe va chon.

    python skills/motion-graphics-tan/scripts/bo_tieng.py --ra D:/tam/tieng --xem      # chi in se lam gi
    python skills/motion-graphics-tan/scripts/bo_tieng.py --ra D:/tam/tieng            # xuat ca bo
    python skills/motion-graphics-tan/scripts/bo_tieng.py --ra D:/tam/tieng --chi ding sai
"""
from __future__ import annotations

import argparse
import html
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import tieng_them  # noqa: E402
from sfx import Mix  # noqa: E402

SEED = 11


def xuat(ten: str, thu: Path) -> dict:
    random.seed(SEED)
    s = tieng_them.tao(ten)
    mix = Mix(len(s) / tieng_them.SR + 0.35, seed=SEED)
    mix.put(0.05, s, 0.9)
    do = mix.master(-14.0, fade_out=0.05)
    mix.write(str(thu / f"{ten}.wav"))
    return do


def trang(thu: Path, ds: list[str]) -> None:
    hang = "\n".join(
        f'<tr><td><b>{t}</b></td><td>{html.escape(tieng_them.DANH_MUC[t]["mo_ta"])}</td>'
        f'<td>{html.escape(tieng_them.DANH_MUC[t]["khi_dung"])}</td><td><audio controls preload="none" src="{t}.wav"></audio></td></tr>'
        for t in ds)
    (thu / "nghe-thu.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Nghe thử tiếng động</title>'
        '<style>body{font:15px system-ui;margin:24px}td{padding:6px 12px;border-bottom:1px solid #ddd}</style>'
        f"<h2>Tiếng động thêm ({len(ds)})</h2><table>{hang}</table>", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ra", type=Path, required=True, help="thu muc xuat")
    ap.add_argument("--chi", nargs="*", help="chi cac tieng nay")
    ap.add_argument("--xem", action="store_true", help="chi in se lam gi, khong ghi file")
    a = ap.parse_args(argv)
    ds = a.chi or list(tieng_them.DANH_MUC)
    la = [t for t in ds if t not in tieng_them.DANH_MUC]
    if la:
        print(f"khong co tieng: {la}. Co: {', '.join(tieng_them.DANH_MUC)}")
        return 2
    for t in ds:
        print(f"{t:10} {tieng_them.DANH_MUC[t]['mo_ta']:32} {tieng_them.DANH_MUC[t]['khi_dung']}")
    if a.xem:
        print(f"(chi xem) se ghi {len(ds)} WAV + nghe-thu.html vao {a.ra}")
        return 0
    a.ra.mkdir(parents=True, exist_ok=True)
    for t in ds:
        do = xuat(t, a.ra)
        print(f"  {t}.wav  {do['lufs']:.1f} LUFS  dinh {do['peak_db']:.1f} dB")
    trang(a.ra, ds)
    print(f"xong: mo {a.ra / 'nghe-thu.html'} de nghe")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
