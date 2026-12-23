#!/usr/bin/env python3
"""Do do rung tay cua mot doan clip, de cat bo khuc rung truoc khi dung.

    python do_rung.py CLIP.MP4 VAO RA [--nguong 1.5]

Cach do: lay 10 khung/giay o 320x180, tim do dich toan khung giua hai khung lien tiep
(phase correlation), cong don thanh duong di cua may quay, roi tru di duong di da lam
muot (trung binh 9 diem). Phan con lai la dao dong nhanh = rung tay. Pan/tilt cham
khong bi tinh la rung.

Bai hoc 23/12/2026: lam muot bang np.convolve(..., 'same') de 0 o hai dau nen dau va
cuoi doan nao cung bao rung gia (4-8 px). Dem mep bang gia tri mep (mode='edge') van
bao rung gia khi may lia deu (2,2 px). Dung np.pad mode='reflect', reflect_type='odd'
de giu ca huong lia. Xem test TestDoRungMep.
"""
import argparse
import subprocess

import numpy as np

W, H, FPS_DO, CUA_SO = 320, 180, 10, 9


def rung_tu_duong_di(dich):
    """dich: mang (n, 2) do dich dx, dy giua hai khung lien tiep -> do rung tung khung (px o 320 rong)."""
    dich = np.asarray(dich, dtype=np.float64).reshape(-1, 2)
    if len(dich) == 0:
        return np.zeros(0)
    duong = np.cumsum(dich, axis=0)
    k = np.ones(CUA_SO) / CUA_SO
    lech = CUA_SO // 2
    dem = np.pad(duong, ((lech, lech), (0, 0)), mode="reflect", reflect_type="odd")
    muot = np.stack([np.convolve(dem[:, i], k, "valid") for i in (0, 1)], axis=1)
    return np.linalg.norm(duong - muot, axis=1)


def do_clip(duong_dan, vao, ra):
    import cv2
    cv2.setNumThreads(1)
    lenh = ["ffmpeg", "-v", "error", "-threads", "2", "-ss", str(vao), "-t", str(ra - vao), "-i", duong_dan,
            "-vf", f"fps={FPS_DO},scale={W}:{H},format=gray", "-f", "rawvideo", "-"]
    tao = {"creationflags": 0x4000} if hasattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS") else {}
    p = subprocess.Popen(lenh, stdout=subprocess.PIPE, **tao)
    dich, truoc = [], None
    while True:
        b = p.stdout.read(W * H)
        if len(b) < W * H:
            break
        g = np.frombuffer(b, np.uint8).reshape(H, W).astype(np.float32)
        if truoc is not None:
            (dx, dy), _ = cv2.phaseCorrelate(truoc, g)
            dich.append((dx, dy))
        truoc = g
    p.wait()
    return rung_tu_duong_di(dich)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("clip")
    ap.add_argument("vao", type=float)
    ap.add_argument("ra", type=float)
    ap.add_argument("--nguong", type=float, default=1.5, help="px o 320 rong; 1,5 px ~ 9 px o 1920")
    a = ap.parse_args()
    r = do_clip(a.clip, a.vao, a.ra)
    for i in range(0, len(r), FPS_DO // 2):
        v = float(r[i:i + FPS_DO // 2].max())
        print(f"{a.vao + i / FPS_DO:6.1f}s rung {v:4.1f} {'RUNG' if v >= a.nguong else ''}")


if __name__ == "__main__":
    main()
