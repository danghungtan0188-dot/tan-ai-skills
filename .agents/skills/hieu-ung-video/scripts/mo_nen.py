#!/usr/bin/env python3
"""Làm mờ nền sau người nói (như "Background blur" của CapCut). Hai kiểu:

    python mo_nen.py vao.mp4 -o ra.mp4                           # kiểu elip (mặc định): nhẹ, chạy cả video được
    python mo_nen.py vao.mp4 -o ra.mp4 --tu 10 --den 18 --muc 14 # chỉ một đoạn, mờ ít hơn
    python mo_nen.py vao.mp4 -o ra.mp4 --kieu tach --tu 10 --den 18   # tách người thật: đẹp hơn, NẶNG
    python mo_nen.py vao.mp4 -o ra.mp4 --xem                     # in kế hoạch + lệnh, không render

- **elip**: dò mặt (YuNet, như `khung_doc.py`) mỗi 0,2 giây → vẽ mặt nạ đầu + thân hình elip quanh từng người, mép mềm,
  trượt mượt theo người → giữ nét trong mặt nạ, làm mờ ngoài. Cảnh không có mặt thì **để nguyên**, không mờ bừa.
  Nhanh, nhưng mép người không sát (tay giơ rộng có thể bị mờ một phần).
- **tach**: tách người khỏi nền bằng `npx hyperframes remove-background` (u2net_human_seg, Apache-2.0, như
  `video-marketing/scripts/tach_nguoi.py`), đặt người lên chính hình đó đã làm mờ. Mép sát người.
  Rất nặng: chỉ cho đoạn ≤ 30 giây, chia khúc 8 giây, nghỉ giữa các khúc. Lần đầu tải mô hình: **hỏi người dùng trước**.

Không dùng cho tư liệu bản tin khi chưa được yêu cầu (đổi hình gốc). Không ghi đè file vào.
ffmpeg `-threads 2`, OpenCV 2 luồng.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import khung_doc as kd  # noqa: E402

HYPERFRAMES = "hyperframes@0.8.226"
KHUC = 8.0             # giây mỗi khúc khi tách người
TOI_DA_TACH = 30.0     # giây, đoạn dài nhất cho kiểu tach
NGHI = 15              # giây nghỉ giữa hai khúc tách (máy hay nóng)
TI_LE_MAT_NA = 4       # mặt nạ vẽ ở 1/4 kích thước rồi phóng lên (nhẹ)


# ---------- kiểu elip ----------

def elip_nguoi(mat: tuple[float, float, float, float]) -> list[tuple[float, float, float, float]]:
    """Từ hộp mặt (0–1) → 2 elip (cx, cy, bán trục ngang, bán trục dọc) chuẩn hoá: đầu và thân."""
    x0, y0, x1, y1 = mat
    fw, fh = x1 - x0, y1 - y0
    cx = (x0 + x1) / 2
    dau = (cx, (y0 + y1) / 2 - 0.1 * fh, 0.95 * fw, 1.0 * fh)
    than = (cx, y1 + 2.4 * fh, 2.3 * fw, 2.8 * fh)
    return [dau, than]


def ke_hoach_elip(mau: list[kd.Mau]) -> list[tuple[float, list[tuple[float, float, float, float]]]]:
    """[(giây, [elip…])] đã làm mượt; mỗi người giữ thứ tự trái → phải. Không mặt → danh sách rỗng."""
    tho = [(m.t, sorted(m.mat, key=lambda b: b[0])[:3]) for m in mau]
    ra = []
    r = max(1, round(kd.MUOT / kd.BUOC / 2))
    for i, (t, mat) in enumerate(tho):
        if not mat:
            ra.append((t, []))
            continue
        tron = []
        for j, b in enumerate(mat):        # trung bình trượt từng người theo thứ tự trái → phải
            gan = [tho[k][1][j] for k in range(max(0, i - r), min(len(tho), i + r + 1))
                   if len(tho[k][1]) == len(mat) and not any(m.doi_canh for m in mau[min(i, k) + 1: max(i, k) + 1])]
            tron.append(tuple(sum(g[q] for g in gan) / len(gan) for q in range(4)))
        ra.append((t, [e for b in tron for e in elip_nguoi(b)]))
    return ra


def mat_na_khung(elip: list[tuple[float, float, float, float]], w: int, h: int):
    import cv2
    import numpy as np
    m = np.zeros((h, w), np.uint8)
    if not elip:
        m[:] = 255           # không có người: giữ nguyên hình, không làm mờ
        return m
    for cx, cy, ax, ay in elip:
        cv2.ellipse(m, (round(cx * w), round(cy * h)), (max(1, round(ax * w)), max(1, round(ay * h))),
                    0, 0, 360, 255, -1)
    return m


def lenh_elip(vao: Path, ra: Path, W: int, H: int, fps: float, muc: int, tu: float, den: float | None) -> list[str]:
    mw, mh = W // TI_LE_MAT_NA // 2 * 2, H // TI_LE_MAT_NA // 2 * 2
    cat = (["-ss", f"{tu:.3f}"] if tu > 0 else []) + (["-to", f"{den:.3f}"] if den is not None else [])
    loc = (f"[0:v]split[g][b];[b]scale=iw/4:-2,{kd.lam_mo(muc)},scale={W}:{H},setsar=1[nen];"
           f"[1:v]scale={W}:{H},gblur=sigma={max(4, W // 120)},format=gray[mn];"
           f"[g][mn]alphamerge[nguoi];[nen][nguoi]overlay=0:0:shortest=1,format=yuv420p[v]")
    return (["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"] + cat + ["-i", str(vao.resolve()),
            "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{mw}x{mh}", "-r", f"{fps:.6f}", "-i", "pipe:0",
            "-filter_complex", loc, "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "faster",
            "-crf", "18", "-threads", "2", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(ra.resolve())])


def chay_elip(vao: Path, ra: Path, ke: list, W: int, H: int, fps: float, het: float, muc: int, tu: float,
              den: float | None) -> None:
    mw, mh = W // TI_LE_MAT_NA // 2 * 2, H // TI_LE_MAT_NA // 2 * 2
    p = subprocess.Popen(lenh_elip(vao, ra, W, H, fps, muc, tu, den), stdin=subprocess.PIPE)
    so = int(round(het * fps)) + 2
    j = 0
    try:
        for i in range(so):
            t = i / fps
            while j + 1 < len(ke) and ke[j + 1][0] <= t:
                j += 1
            p.stdin.write(mat_na_khung(ke[j][1], mw, mh).tobytes())
    except (BrokenPipeError, OSError):
        pass                 # ffmpeg đã đủ khung (shortest) và đóng ống
    finally:
        try:
            p.stdin.close()
        except OSError:
            pass
    if p.wait():
        raise SystemExit("ffmpeg lỗi khi làm mờ nền (elip)")


# ---------- kiểu tach ----------

def chia_khuc(tu: float, den: float, khuc: float = KHUC) -> list[tuple[float, float]]:
    ra, t = [], tu
    while t < den - 1e-6:
        ra.append((round(t, 3), round(min(den, t + khuc), 3)))
        t += khuc
    if len(ra) > 1 and ra[-1][1] - ra[-1][0] < 2.0:     # khúc cuối quá ngắn: gộp vào khúc trước
        ra[-2] = (ra[-2][0], ra[-1][1])
        ra.pop()
    return ra


def lenh_ghep_tach(doan: Path, nguoi: Path, ra: Path, muc: int, W: int, H: int) -> list[str]:
    """doan: khúc gốc (mp4, có tiếng). nguoi: người đã tách (webm VP9 có alpha), cùng mốc giờ với doan."""
    loc = (f"[0:v]scale=iw/4:-2,{kd.lam_mo(muc)},scale={W}:{H},setsar=1[nen];"
           f"[1:v]scale={W}:{H},format=yuva420p[ng];[nen][ng]overlay=0:0:shortest=1,format=yuv420p[v]")
    return ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(doan), "-c:v", "libvpx-vp9",
            "-i", str(nguoi), "-filter_complex", loc, "-map", "[v]", "-map", "0:a?", "-c:v", "libx264",
            "-preset", "faster", "-crf", "18", "-threads", "2", "-c:a", "aac", "-b:a", "192k", str(ra)]


def chay_tach(vao: Path, ra: Path, tu: float, den: float, muc: int, td: Path, W: int, H: int) -> None:
    if not shutil.which("npx"):
        raise SystemExit("Kiểu tach cần Node (npx). Dùng kiểu elip, hoặc cài Node.")
    xong = []
    khuc = chia_khuc(tu, den)
    for i, (a, b) in enumerate(khuc):
        doan, nguoi, kq = td / f"d{i}.mp4", td / f"n{i}.webm", td / f"k{i}.mp4"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}",
                        "-i", str(vao), "-c:v", "libx264", "-preset", "faster", "-crf", "16", "-threads", "2",
                        "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p", str(doan)], check=True)
        print(f"  khúc {i + 1}: {a:.1f}–{b:.1f}s tách người…", flush=True)
        subprocess.run(["npx", "-y", HYPERFRAMES, "remove-background", str(doan), "-o", str(nguoi),
                        "--device", "cpu", "--quality", "balanced"], check=True, shell=sys.platform == "win32")
        subprocess.run(lenh_ghep_tach(doan, nguoi, kq, muc, W, H), check=True)
        xong.append(kq)
        if i + 1 < len(khuc):
            time.sleep(NGHI)
    ds = td / "ds.txt"
    ds.write_text("".join(f"file '{p.as_posix()}'\n" for p in xong), encoding="utf-8")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(ds),
                    "-c", "copy", "-movflags", "+faststart", str(ra.resolve())], check=True)


def main(argv: list[str] | None = None) -> int:
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vao", type=Path)
    ap.add_argument("-o", "--ra", type=Path, required=True)
    ap.add_argument("--kieu", default="elip", choices=["elip", "tach"])
    ap.add_argument("--muc", type=int, default=18, help="độ mờ nền (bán kính boxblur trên ảnh 1/4), 6–30")
    ap.add_argument("--tu", type=float, default=0.0)
    ap.add_argument("--den", type=float)
    ap.add_argument("--xem", action="store_true")
    ap.add_argument("--anh-kiem", type=Path, help="render xong chụp 8 khung vào ảnh này")
    a = ap.parse_args(argv)
    if not a.vao.exists():
        ap.error(f"không thấy {a.vao}")
    if a.ra.resolve() == a.vao.resolve():
        ap.error("không ghi đè file vào")
    if not 2 <= a.muc <= 40:
        ap.error("--muc trong khoảng 2–40")
    dai = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(a.vao)], capture_output=True, text=True, check=True).stdout.strip())
    den = min(a.den, dai) if a.den is not None else None
    het = (den if den is not None else dai) - a.tu
    a.ra.parent.mkdir(parents=True, exist_ok=True)
    if a.kieu == "tach":
        if den is None or het > TOI_DA_TACH:
            ap.error(f"kiểu tach cần --tu/--den, đoạn ≤ {TOI_DA_TACH:.0f} giây (máy hay nóng)")
        khuc = chia_khuc(a.tu, den)
        print(f"tach: {het:.1f}s, {len(khuc)} khúc: " + ", ".join(f"{x:.1f}–{y:.1f}" for x, y in khuc))
        if a.xem:
            return 0
        kt = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                             "-of", "csv=p=0", str(a.vao)], capture_output=True, text=True, check=True).stdout
        W, H = (int(x) for x in kt.strip().split(",")[:2])
        with tempfile.TemporaryDirectory() as td:
            chay_tach(a.vao, a.ra, a.tu, den, a.muc, Path(td), W, H)
    else:
        mau, (W, H, fps) = kd.quet(a.vao, a.tu, den)
        ke = ke_hoach_elip(mau)
        co = sum(1 for _, e in ke if e)
        print(f"elip: {W}x{H} {fps:.2f} fps, {het:.1f}s, {co}/{len(ke)} mẫu có người (mẫu không người: giữ nguyên)")
        if a.xem:
            print(subprocess.list2cmdline(lenh_elip(a.vao, a.ra, W, H, fps, a.muc, a.tu, den)))
            return 0
        chay_elip(a.vao, a.ra, ke, W, H, fps, het, a.muc, a.tu, den)
    print(f"-> {a.ra}")
    if a.anh_kiem:
        kd.anh_kiem(a.ra, a.anh_kiem)
        print(f"-> {a.anh_kiem}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
