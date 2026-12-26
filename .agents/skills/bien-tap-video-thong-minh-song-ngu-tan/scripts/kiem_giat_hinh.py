"""Soi video da dung tim GIAT HINH: chuyen dong khong deu nhip vi khung bi lap (khung dung giua chuyen dong)
hoac khung bi rot (hinh nhay coc).

Bai hoc 17/11/2026 (phong su "80 nam Van hoa soi duong"): do hoa dung 30 hinh/giay ghep vao ban 25 hinh/giay
-> "cac khuc do hoa dang bi rung", nguoi dung phai tu phat hien. Xem tung khung tinh khong bao gio thay loi nay:
phai do tren CHUYEN DONG cua ban da render.

    python kiem_giat_hinh.py BAN_DUNG.mp4
    python kiem_giat_hinh.py BAN_DUNG.mp4 --bo 0:6     # bo qua doan co y dung hinh (vd. intro giat co chu dich)

Cach do: moi khung thu nho 128x72 xam; d[i] = do lech trung binh giua khung i va i+1.
  - KHUNG LAP: d gan 0 trong khi hai ben deu dang chuyen dong ro  -> hinh khung lai mot nhip.
  - KHUNG ROT: d lon gap ~2 lan hai ben (chua toi muc cat canh)    -> hinh nhay coc mot nhip.
Mot lan le te co the la that (vat dung lai): can >= 3 loi gan nhau moi thanh mot doan.
  - Doan loi lap lai DEU NHIP (30 -> 25 cu 5 khung, 24 -> 25 cu 25 khung) = GIAT do lech so hinh/giay -> KHONG DAT.
  - Doan loi cach quang khong deu = co the la chuyen dong that (may cam tay) -> in XEM LAI, khong tinh truot.
Khong do: rung nho duoi 1 diem anh (chu run run khi render ban nhap) - van phai xem bang mat.
Exit 0 = khong giat deu nhip; 1 = co (in moc giay, kieu loi, nhip).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

W, H = 128, 72


def fps_video(f: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                        "-of", "default=nw=1:nk=1", str(f)], capture_output=True, text=True, check=True)
    a, _, b = r.stdout.strip().partition("/")
    return float(a) / float(b or 1)


def do_lech(f: Path):
    """Do lech trung binh (0-255) giua moi cap khung lien tiep, o do phan giai goc ve thoi gian."""
    import numpy as np
    p = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(f), "-an", "-vf",
                          f"scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    co = W * H
    truoc = None
    d = []
    assert p.stdout is not None
    while True:
        b = p.stdout.read(co)
        if len(b) < co:
            break
        k = np.frombuffer(b, dtype=np.uint8).astype(np.int16)
        if truoc is not None:
            d.append(float(np.abs(k - truoc).mean()))
        truoc = k
    p.wait()
    if p.returncode:
        raise RuntimeError(f"ffmpeg loi khi doc {f}")
    return np.array(d, dtype=np.float32)


def tim_loi(d, dong: float = 0.3, lap: float = 0.25, rot: float = 1.7, cat: float = 3.5):
    """Tra ve list (chi so cap khung, 'lap'|'rot').
    dong: hai ben phai lech >= dong moi coi la dang chuyen dong; lap: lech <= lap*hai ben la khung dung;
    rot: lech >= rot*hai ben la khung rot; >= cat*hai ben coi la cat canh (bo qua)."""
    import numpy as np
    loi = []
    n = len(d)
    for i in range(2, n - 2):
        ben = np.array([d[i - 2], d[i - 1], d[i + 1], d[i + 2]])
        if ben.min() < dong * 0.5:
            continue  # canh gan dung yen hoac vua cat: khong ket luan
        m = float(np.median(ben))
        if m < dong:
            continue
        # hai ben phai deu nhau thi moi la chuyen dong deu bi gay nhip (tranh nham chuyen dong tang toc that)
        if ben.max() > 2.2 * ben.min():
            continue
        if d[i] <= lap * m:
            loi.append((i, "lap"))
        elif rot * m <= d[i] < cat * m:
            loi.append((i, "rot"))
    return loi


def gom_doan(loi, fps: float, it_nhat: int = 3, cua_so: float = 2.0, bo=()):
    """Gom loi gan nhau thanh doan {dau, cuoi, lap, rot, khung, nhip}; chi giu doan co >= it_nhat loi.
    nhip = so khung giua hai loi neu loi lap lai deu (giat do lech so hinh/giay), None neu khong deu."""
    doan = []
    for i, kieu in loi:
        t = (i + 1) / fps
        if any(a <= t <= b for a, b in bo):
            continue
        if not doan or t - doan[-1]["cuoi"] > cua_so:
            doan.append({"dau": t, "cuoi": t, "lap": 0, "rot": 0, "khung": []})
        x = doan[-1]
        x["cuoi"] = t
        x[kieu] += 1
        x["khung"].append(i)
    ra = []
    for x in doan:
        if x["lap"] + x["rot"] < it_nhat:
            continue
        # Lech so hinh/giay de loi lap lai DEU NHIP (30 -> 25: cu 5 khung; 24 -> 25: cu 25 khung).
        # Loi cach quang khong deu thuong la chuyen dong that (may cam tay, vat tang toc) -> chi bao xem lai.
        cach = [b - a for a, b in zip(x["khung"], x["khung"][1:])]
        nhip = max(set(cach), key=cach.count)
        x["nhip"] = nhip if len(cach) >= 3 and cach.count(nhip) * 2 >= len(cach) else None
        ra.append(x)
    return ra


def doc_bo(s: str) -> tuple[float, float]:
    a, b = s.split(":")
    return float(a), float(b)


def mmss(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:05.2f}"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", type=Path)
    ap.add_argument("--bo", type=doc_bo, action="append", default=[], help="khoang bo qua GIAY_DAU:GIAY_CUOI")
    ap.add_argument("--it-nhat", type=int, default=3, help="so khung loi toi thieu trong 2 giay de bao mot doan")
    a = ap.parse_args()
    fps = fps_video(a.video)
    d = do_lech(a.video)
    doan = gom_doan(tim_loi(d), fps, a.it_nhat, bo=a.bo)
    print(f"{a.video.name}: {len(d) + 1} khung, {fps:g} hinh/giay")
    giat = [x for x in doan if x["nhip"]]
    nghi = [x for x in doan if not x["nhip"]]

    def in_doan(x) -> None:
        kieu = []
        if x["lap"]:
            kieu.append(f"{x['lap']} khung lap (hinh khung lai)")
        if x["rot"]:
            kieu.append(f"{x['rot']} khung rot (hinh nhay coc)")
        if x["nhip"]:
            kieu.append(f"deu nhip cu {x['nhip']} khung")
        print(f"  {mmss(x['dau'])} -> {mmss(x['cuoi'])}: {', '.join(kieu)}")

    if nghi:
        print(f"XEM LAI BANG MAT ({len(nghi)} doan loi khong deu nhip, co the la chuyen dong that):")
        for x in nghi:
            in_doan(x)
    if not giat:
        print("DAT: khong thay doan giat deu nhip (lech so hinh/giay).")
        return 0
    print(f"KHONG DAT: {len(giat)} doan giat deu nhip")
    for x in giat:
        in_doan(x)
    print("Nguyen nhan hay gap: do hoa/clip khac so hinh/giay voi ban dung (30 -> 25, 24 -> 25); "
          "dung lai hoac doi clip do bang noi khung (minterpolate) ve dung so hinh/giay cua ban dung "
          "(do hoa Remotion: REMOTION_FPS=25).")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
