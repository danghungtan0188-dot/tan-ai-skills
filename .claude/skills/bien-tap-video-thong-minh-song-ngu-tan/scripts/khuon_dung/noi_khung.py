"""Lam cham muot: them khung moi o giua hai khung goc thay vi lap lai khung cu.

Clip 24 hinh/giay lam cham 0,7 chi con ~17 hinh/giay; lap khung cho du 25 thi hinh khung lai deu nhip (kiem_giat_hinh.py
bao KHONG DAT). Tron hai khung (framerate) het giat nhung co bong mo; minterpolate sach nhung rat nang.
O day: do chuyen dong bang DIS tren anh thu nho 480x270, keo hai khung goc ve dung thoi diem roi hoa vao nhau.
"""
from __future__ import annotations

import cv2
import numpy as np

W_NHO = 480
LECH_CAT = 45.0  # hai khung goc khac nhau hon muc nay (0-255) = cat canh ben trong clip: khong noi


def can_noi(fps_goc: float, toc: float, fps: float) -> bool:
    """Chi noi khi lam cham ma so khung goc khong du cho moi khung ra mot khung rieng."""
    return toc < 1 and fps_goc * toc < fps - 0.01


def _nho(g):
    h, w = g.shape[:2]
    return cv2.cvtColor(cv2.resize(g, (W_NHO, max(16, round(h * W_NHO / w))), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)


class Cap:
    """Mot cap khung goc lien tiep; giua(x) tra khung tai vi tri x (0..1) giua hai khung."""

    def __init__(self, a, b):
        self.a, self.b = a, b
        na, nb = _nho(a), _nho(b)
        self.lech = float(cv2.absdiff(na, nb).mean())
        self.noi = 0.05 < self.lech < LECH_CAT  # gan nhu giong het, hoac cat canh: khoi tinh
        if not self.noi:
            return
        dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        h, w = a.shape[:2]
        ty = w / na.shape[1]
        self.ab = cv2.resize(cv2.GaussianBlur(dis.calc(na, nb, None), (0, 0), 1.5), (w, h)) * ty
        self.ba = cv2.resize(cv2.GaussianBlur(dis.calc(nb, na, None), (0, 0), 1.5), (w, h)) * ty
        x, y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        self.luoi = np.dstack([x, y])

    def giua(self, x: float):
        if x < 0.02:
            return self.a
        if x > 0.98:
            return self.b
        if not self.noi:
            return self.a if x < 0.5 else self.b
        ka = cv2.remap(self.a, self.luoi - self.ab * x, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        kb = cv2.remap(self.b, self.luoi - self.ba * (1 - x), None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return cv2.addWeighted(ka, 1 - x, kb, x, 0)


def noi(khung, fps_goc: float, toc: float, fps: float, n: int):
    """n khung ra tu day khung goc (fps_goc hinh/giay) phat o toc do toc. Het nguon thi giu khung cuoi."""
    it = iter(khung)
    a = next(it, None)
    if a is None:
        return
    b, cap, o, buoc = next(it, None), None, 0, fps_goc * toc / fps
    for i in range(n):
        p = i * buoc
        while b is not None and p >= o + 1:
            a, b, cap, o = b, next(it, None), None, o + 1
        if b is None:
            yield a
            continue
        if cap is None:
            cap = Cap(a, b)
        yield cap.giua(p - o)
