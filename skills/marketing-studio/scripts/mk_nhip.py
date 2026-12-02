#!/usr/bin/env python3
"""Do nhip nhac (BPM, moc phach) va goi y moc cat canh trung phach.

  python mk_nhip.py nhac.mp3                    # in BPM + 16 phach dau
  python mk_nhip.py nhac.mp3 --canh 8 --dai 30  # goi y 8 moc cat canh trong 30 s, trung phach manh (dau o nhip 4)
  python mk_nhip.py nhac.wav --json nhip.json

Chi doc file, khong ghi gi tru --json. .wav doc truc tiep; dinh dang khac giai ma bang ffmpeg (2 luong).
Cach do: duong bao "bat dau am" (spectral flux) -> tu tuong quan tim BPM 60-180 -> chon pha phach khop nhat.
Ket qua la goi y: nhac co nhip tu do (piano rubato) thi do kem, nghe lai truoc khi chot.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 11025
BUOC = 256  # mau / khung -> ~23 ms


def doc_am(p: Path) -> np.ndarray:
    if p.suffix.lower() == ".wav":
        with wave.open(str(p), "rb") as w:
            n, kenh, rong, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
            if rong != 2:
                raise SystemExit("wav can 16-bit PCM")
            x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        x = x.reshape(-1, kenh).mean(axis=1)
        if sr != SR:  # doi tan so don gian (noi suy) - du cho do nhip
            t = np.arange(0, len(x) / sr, 1 / SR)
            x = np.interp(t, np.arange(len(x)) / sr, x).astype(np.float32)
        return x
    r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768


def duong_bao(x: np.ndarray) -> np.ndarray:
    """Spectral flux: tong phan nang luong pho tang len giua hai khung lien tiep."""
    n = 1024
    if len(x) < n * 4:
        raise SystemExit("file qua ngan de do nhip")
    so = 1 + (len(x) - n) // BUOC
    khung = np.lib.stride_tricks.as_strided(x, shape=(so, n), strides=(x.strides[0] * BUOC, x.strides[0]))
    pho = np.abs(np.fft.rfft(khung * np.hanning(n), axis=1))
    pho = np.log1p(pho * 100)
    flux = np.maximum(np.diff(pho, axis=0), 0).sum(axis=1)
    flux = flux - np.convolve(flux, np.ones(16) / 16, mode="same")  # bo nen cham
    return np.maximum(flux, 0)


def do_bpm(env: np.ndarray, bpm_min: float = 60, bpm_max: float = 180) -> float:
    khung_s = BUOC / SR
    e = env - env.mean()
    ac = np.correlate(e, e, mode="full")[len(e) - 1:] / np.arange(len(e), 0, -1)  # chuan hoa theo so mau trung nhau
    tre = np.arange(len(ac)) * khung_s
    hop = (tre >= 60 / bpm_max) & (tre <= 60 / bpm_min)
    i = np.flatnonzero(hop)
    diem = ac[i] * (1 + 0.15 * np.exp(-((60 / tre[i] - 120) / 40) ** 2))  # nghieng nhe ve 120 BPM khi ngang nhau
    k = int(i[int(np.argmax(diem))])
    # Nham quang tam: chu ky 2 phach giong het 1 phach -> neu nua do tre cung manh thi lay nhip nhanh gap doi
    while k // 2 - 1 >= i[0] and ac[k // 2 - 1:k // 2 + 2].max() >= 0.6 * ac[k]:
        k = k // 2 - 1 + int(np.argmax(ac[k // 2 - 1:k // 2 + 2]))
    if 1 <= k < len(ac) - 1:  # noi suy dinh cho chinh xac hon khung 23 ms
        a, b, c = ac[k - 1], ac[k], ac[k + 1]
        d = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0.0
        return 60 / ((k + d) * khung_s)
    return 60 / (k * khung_s)


def moc_phach(env: np.ndarray, bpm: float) -> np.ndarray:
    khung_s = BUOC / SR
    chu_ky = 60 / bpm / khung_s
    tot, pha_tot = -1.0, 0.0
    for pha in np.arange(0, chu_ky, 0.25):
        idx = np.round(np.arange(pha, len(env), chu_ky)).astype(int)
        s = env[idx[idx < len(env)]].sum()
        if s > tot:
            tot, pha_tot = s, pha
    return np.arange(pha_tot, len(env), chu_ky) * khung_s


def goi_y_cat(phach: np.ndarray, so_canh: int, dai: float) -> list[float]:
    """Chia deu so_canh trong dai giay roi bam vao phach gan nhat, uu tien phach dau o nhip 4/4."""
    if len(phach) < 2 or so_canh < 2:
        return []
    nhip, manh, moc = float(np.diff(phach).mean()), phach[::4], []
    for k in range(1, so_canh):
        muc = dai * k / so_canh
        gan_manh = manh[np.argmin(abs(manh - muc))]
        t = gan_manh if abs(gan_manh - muc) <= 2 * nhip else phach[np.argmin(abs(phach - muc))]
        moc.append(round(float(t), 2))
    return sorted(set(moc))


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nhac", type=Path)
    ap.add_argument("--bpm", type=float, help="biet truoc BPM thi dua vao (bo qua buoc do)")
    ap.add_argument("--canh", type=int, help="so canh muon cat")
    ap.add_argument("--dai", type=float, help="do dai video (giay) khi goi y cat canh")
    ap.add_argument("--json", type=Path, help="ghi ket qua ra file json")
    a = ap.parse_args()
    if not a.nhac.is_file():
        ap.error(f"khong thay file {a.nhac}")
    env = duong_bao(doc_am(a.nhac))
    bpm = a.bpm or do_bpm(env)
    phach = moc_phach(env, bpm)
    print(f"BPM ~ {bpm:.1f} (1 phach = {60 / bpm:.3f} s, 1 o nhip 4/4 = {240 / bpm:.2f} s)")
    print("16 phach dau:", ", ".join(f"{t:.2f}" for t in phach[:16]))
    kq = {"bpm": round(bpm, 2), "phach": [round(float(t), 3) for t in phach]}
    if a.canh and a.dai:
        kq["cat"] = goi_y_cat(phach[phach <= a.dai], a.canh, a.dai)
        print(f"Goi y {a.canh} canh trong {a.dai:g} s, cat o:", ", ".join(f"{t:.2f}" for t in kq["cat"]))
    if a.json:
        a.json.write_text(json.dumps(kq, ensure_ascii=False), encoding="utf-8")
        print("Da ghi", a.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
