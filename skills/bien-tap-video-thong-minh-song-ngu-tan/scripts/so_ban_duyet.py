"""So phim sap giao voi BAN ANH DA DUYET: canh nao khac ma anh chua cho phep thi bao ra, khong duoc giao.

Bai hoc 01/01/2027 (phong su Cong an xa): anh bao sua vai canh lap gan cuoi, may thay luon canh da duyet o cho khac
-> nguoi dung: "keu co nhiu do thay anh tum lum luon", "lam la phai hoi toi".

    python so_ban_duyet.py DA_DUYET.mp4 SAP_GIAO.mp4
    python so_ban_duyet.py DA_DUYET.mp4 SAP_GIAO.mp4 --cho-phep 312:318 --cho-phep 543:550   # cho anh da bao doi

Cach do: 2 khung/giay, ban do duong net 128x72, so voi khung cung giay (xe dich toi da 0,5 s) cua ban da duyet.
Nguong 0,75 do tren 57 canh that: canh giu nguyen (ke ca them lua vang, chuyen canh) thap nhat 0,87; hai canh khac nhau cao nhat 0,62.
Doi mau, lam net, them lop phu mong thi KHONG bao. May khong biet doi chu nho hay doi loi doc: van phai xem va nghe.
Exit 0 = khop; 1 = co canh khac (in tung khuc); 2 = khong doc duoc phim.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

W, H = 128, 72
FPS, NGUONG, XE_DICH, BEN = 2, 0.75, 1, 3   # tinh bang khung: lech 0,5 s van la khop; khac 3 khung lien (1,5 s) moi bao, vi chuyen canh moi cham 2 khung
NET_TOI_THIEU = 1.0                         # duoi muc nay la khung phang (man den, nen tron)


def khung(f: Path):
    """(vector duong net da chuan hoa, do net) cua tung khung."""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-threads", "4", "-i", str(f), "-an", "-vf",
                        f"fps={FPS},scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True)
    if r.returncode or len(r.stdout) < W * H:
        raise ValueError(f"không đọc được phim {f}: {r.stderr.decode('utf-8', 'replace').strip()[-200:]}")
    a = np.frombuffer(r.stdout, dtype=np.uint8).astype(np.float32)
    a = a[: len(a) // (W * H) * W * H].reshape(-1, H, W)
    g = (np.abs(np.diff(a, axis=2))[:, :-1, :] + np.abs(np.diff(a, axis=1))[:, :, :-1]).reshape(len(a), -1)
    net = g.mean(axis=1)
    g = g - net[:, None]
    g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-6
    return g, net


def so(duyet, moi, cho_phep=()) -> list[tuple[float, float, float]]:
    """Cac khuc (giay dau, giay cuoi, do giong thap nhat) khac ban da duyet. Phim moi ngan hon thi phan mat cung bi bao."""
    (a, na), (b, nb) = duyet, moi
    giong = []
    for i in range(max(len(a), len(b))):
        if i >= len(b) or i - XE_DICH >= len(a):
            giong.append(0.0)      # mot ban da het phim
            continue
        ds = range(max(0, i - XE_DICH), min(len(a), i + XE_DICH + 1))
        if nb[i] < NET_TOI_THIEU:  # khung phang: chi khop voi khung phang
            giong.append(1.0 if min(na[j] for j in ds) < NET_TOI_THIEU * 1.5 else 0.0)
        else:
            giong.append(max(float(a[j] @ b[i]) for j in ds))
    khac, dau = [], None
    for i in range(len(giong) + 1):
        xau = i < len(giong) and giong[i] < NGUONG and not any(x <= i / FPS <= y for x, y in cho_phep)
        if xau and dau is None:
            dau = i
        elif not xau and dau is not None:
            if i - dau >= BEN:
                khac.append((dau / FPS, i / FPS, round(min(giong[dau:i]), 2)))
            dau = None
    return khac


def doc_khoang(s: str) -> tuple[float, float]:
    x, y = (float(v) for v in s.split(":"))
    if not 0 <= x < y:
        raise argparse.ArgumentTypeError("khoảng phải là GIÂY_ĐẦU:GIÂY_CUỐI, đầu nhỏ hơn cuối")
    return x, y


def mmss(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:04.1f}"


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("da_duyet", type=Path)
    ap.add_argument("sap_giao", type=Path)
    ap.add_argument("--cho-phep", type=doc_khoang, action="append", default=[], help="khuc anh da bao doi, GIAY_DAU:GIAY_CUOI")
    a = ap.parse_args(argv)
    try:
        duyet, moi = khung(a.da_duyet), khung(a.sap_giao)
    except (OSError, ValueError) as e:
        print(e, file=sys.stderr)
        return 2
    khac = so(duyet, moi, a.cho_phep)
    for x, y, g in khac:
        print(f"KHÁC  {mmss(x)}–{mmss(y)}  giống {g:g}")
    print(f"KẾT LUẬN: {'KHỚP BẢN ĐÃ DUYỆT' if not khac else f'{len(khac)} KHÚC KHÁC, chưa được anh cho phép'} "
          f"({len(moi[0])} khung, cho phép {len(a.cho_phep)} khúc)")
    return 1 if khac else 0


if __name__ == "__main__":
    raise SystemExit(main())
