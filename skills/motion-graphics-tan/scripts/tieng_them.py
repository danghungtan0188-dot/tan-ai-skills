"""12 tieng dong them, tu tao bang Python thuan (cung kieu bo sfx MIT, khong sua code goc trong sfx/).

Moi ham tra mau mono 48 kHz (list float, khoang -1..1). Dung random cua module (seed qua Mix) nen tat dinh.
Dat vao phim:  from sfx import Mix; import tieng_them;  mix.put(t, tieng_them.tao("ding"), 0.8)
Nghe thu ca bo: python skills/motion-graphics-tan/scripts/bo_tieng.py --ra <thu muc>
"""
from __future__ import annotations

import math
import random

from sfx.synth import SR, bandnoise

TAU = 2 * math.pi


def _thoi(n, f):
    return [f(k / SR) for k in range(n)]


def ding(freq=1568.0, dur=0.9):
    """Chuong nho trong: dung, diem nhan, hien ket qua."""
    n = int(dur * SR)
    return _thoi(n, lambda t: min(1, t / 0.002) * (
        math.sin(TAU * freq * t) * math.exp(-t / 0.32)
        + 0.35 * math.sin(TAU * freq * 2.4 * t) * math.exp(-t / 0.09)
        + 0.15 * math.sin(TAU * freq * 4.1 * t) * math.exp(-t / 0.04)))


def tien(dur=1.1):
    """Tien vao (ka-ching): gia, doanh thu, tiet kiem."""
    n = int(dur * SR)
    tach = bandnoise(int(0.05 * SR), lambda k: 3200, q=0.4)
    out = [0.0] * n
    for k, x in enumerate(tach):
        out[k] += x * math.exp(-k / (0.008 * SR)) * 2.0
    for t0, f in ((0.07, 2093.0), (0.16, 2637.0)):
        i0 = int(t0 * SR)
        for k in range(n - i0):
            t = k / SR
            out[i0 + k] += 0.7 * min(1, t / 0.002) * (math.sin(TAU * f * t) + 0.3 * math.sin(TAU * f * 2.76 * t)) * math.exp(-t / 0.35)
    return out


def chup_anh(dur=0.32):
    """Man trap may anh: hien anh tu lieu, chup man hinh, khoanh khac."""
    n = int(dur * SR)
    out = [0.0] * n
    for t0, g, fc in ((0.0, 1.0, 2600), (0.085, 0.75, 1900)):
        i0 = int(t0 * SR)
        m = int(0.04 * SR)
        z = bandnoise(m, lambda k, fc=fc: fc, q=0.5)
        for k in range(min(m, n - i0)):
            t = k / SR
            out[i0 + k] += g * (z[k] * 2.2 + 0.4 * math.sin(TAU * 140 * t)) * math.exp(-t / 0.007)
    return out


def nhip_tim(dur=0.9):
    """Nhip tim (thinh-thinh): hoi hop, cho ket qua, canh bao suc khoe."""
    n = int(dur * SR)
    out = [0.0] * n
    for t0, g in ((0.0, 1.0), (0.22, 0.7)):
        i0 = int(t0 * SR)
        ph = 0.0
        for k in range(min(int(0.3 * SR), n - i0)):
            t = k / SR
            ph += TAU * (48 + 40 * math.exp(-t / 0.03)) / SR
            out[i0 + k] += g * math.tanh(2.2 * math.sin(ph)) * min(1, t / 0.003) * math.exp(-t / 0.07)
    return out


def bum_tram(dur=1.8):
    """Bum tram ha giong (bass drop): lo dien con so lon, mo man. Moi video toi da 1 lan."""
    n = int(dur * SR)
    out, ph, lp = [], 0.0, 0.0
    for k in range(n):
        t = k / SR
        ph += TAU * (32 + 90 * math.exp(-t / 0.18)) / SR
        lp += 0.03 * (random.uniform(-1, 1) - lp)
        s = math.sin(ph) * math.exp(-t / 0.7) + lp * math.exp(-t / 0.04) * 4
        out.append(math.tanh(1.8 * s) * min(1, t / 0.004))
    return out


def glitch(dur=0.45):
    """Nhieu so giat cuc: chu glitch, loi man hinh, canh bao gia mao."""
    n = int(dur * SR)
    out, k = [0.0] * n, 0
    while k < n:
        m = int(random.uniform(0.012, 0.05) * SR)
        kieu = random.random()
        f = random.choice((220, 440, 880, 1760, 3520))
        buoc = random.choice((1, 4, 8, 16))
        g = random.uniform(0.4, 1.0) if random.random() > 0.2 else 0.0
        giu = 0.0
        for j in range(min(m, n - k)):
            if j % buoc == 0:
                t = j / SR
                giu = (1.0 if math.sin(TAU * f * t) > 0 else -1.0) if kieu < 0.5 else random.uniform(-1, 1)
            out[k + j] = g * giu * 0.7
        k += m
    out[0] = out[0] or 0.5
    for j in range(1, min(int(0.01 * SR), n)):
        out[j] = out[j] or 0.6 * (1 if j % 20 < 10 else -1)
    return out


def bong_bong(dur=0.5):
    """Bong bong vo lien tiep: thong tin vui, nhieu muc nho bat len."""
    n = int(dur * SR)
    out = [0.0] * n
    for i, t0 in enumerate((0.0, 0.11, 0.19, 0.3)):
        i0 = int(t0 * SR)
        f0 = 380 + 140 * i
        ph = 0.0
        for k in range(min(int(0.08 * SR), n - i0)):
            t = k / SR
            ph += TAU * f0 * (1 + 6 * t / 0.08) / SR
            out[i0 + k] += (0.9 - 0.12 * i) * math.sin(ph) * min(1, t / 0.001) * math.exp(-t / 0.02)
    return out


def thong_bao(dur=0.8):
    """Thong bao hai not di len (go mo): tin moi, lich, nhac viec."""
    n = int(dur * SR)
    out = [0.0] * n
    for t0, f in ((0.0, 880.0), (0.13, 1318.5)):
        i0 = int(t0 * SR)
        for k in range(n - i0):
            t = k / SR
            out[i0 + k] += min(1, t / 0.002) * (math.sin(TAU * f * t) + 0.4 * math.sin(TAU * f * 4 * t) * math.exp(-t / 0.02)) * math.exp(-t / 0.16)
    return out


def lat_trang(dur=0.4):
    """Lat trang giay: sang muc moi, van ban, bao chi."""
    n = int(dur * SR)
    z = bandnoise(n, lambda k: 1800 + 2600 * (k / n), q=0.45)
    out = []
    for k in range(n):
        x = k / n
        rung = 0.55 + 0.45 * math.sin(TAU * (28 + 30 * x) * k / SR)
        out.append(z[k] * math.sin(math.pi * min(1, x * 1.15)) ** 1.5 * rung * 1.8 + (z[k] * 1.5 if k < 0.01 * SR else 0))
    return out


def bung_tay(dur=0.25):
    """Bung tay (bop ngon): doi canh nhanh, hien dap an, nhip vui."""
    n = int(dur * SR)
    z = bandnoise(n, lambda k: 2300, q=0.3)
    return _thoi(n, lambda t: z[int(t * SR)] * 2.6 * math.exp(-t / 0.012) + 0.5 * math.sin(TAU * 1100 * t) * math.exp(-t / 0.02))


def tich_tac(dur=2.0, nhip=0.5):
    """Dong ho tich-tac: dem nguoc, han chot, thoi gian troi."""
    n = int(dur * SR)
    out = [0.0] * n
    i = 0
    while i * nhip < dur - 0.03:
        i0 = int(i * nhip * SR)
        f = 2900 if i % 2 == 0 else 2300
        z = bandnoise(int(0.025 * SR), lambda k, f=f: f, q=0.4)
        for k, x in enumerate(z):
            if i0 + k < n:
                t = k / SR
                out[i0 + k] += (x * 1.8 + 0.5 * math.sin(TAU * f * 0.5 * t)) * math.exp(-t / 0.004)
        i += 1
    return out


def sai(dur=0.6):
    """Bao sai (buzz hai lan): sai, lua dao, dieu can tranh."""
    n = int(dur * SR)
    out = [0.0] * n
    for t0 in (0.0, 0.26):
        i0 = int(t0 * SR)
        for k in range(min(int(0.2 * SR), n - i0)):
            t = k / SR
            s = sum(math.sin(TAU * 150 * h * t) / h for h in (1, 3, 5, 7))
            out[i0 + k] += 0.8 * s * min(1, t / 0.004) * min(1, (0.2 - t) / 0.02)
    return out


DANH_MUC: dict[str, dict] = {
    "ding": {"ham": ding, "mo_ta": "chuông nhỏ trong", "khi_dung": "đáp án đúng, điểm nhấn, hiện kết quả"},
    "tien": {"ham": tien, "mo_ta": "tiền vào (ka-ching)", "khi_dung": "giá, doanh thu, tiết kiệm"},
    "chup_anh": {"ham": chup_anh, "mo_ta": "màn trập máy ảnh", "khi_dung": "hiện ảnh tư liệu, chụp màn hình"},
    "nhip_tim": {"ham": nhip_tim, "mo_ta": "nhịp tim thình thịch", "khi_dung": "hồi hộp, chờ kết quả, sức khỏe"},
    "bum_tram": {"ham": bum_tram, "mo_ta": "bùm trầm hạ giọng (bass drop)", "khi_dung": "lộ con số lớn, mở màn — tối đa 1 lần mỗi video"},
    "glitch": {"ham": glitch, "mo_ta": "nhiễu số giật cục", "khi_dung": "chữ glitch, lỗi màn hình, cảnh báo giả mạo"},
    "bong_bong": {"ham": bong_bong, "mo_ta": "bong bóng vỡ liên tiếp", "khi_dung": "tin vui, nhiều mục nhỏ bật lên"},
    "thong_bao": {"ham": thong_bao, "mo_ta": "thông báo hai nốt đi lên", "khi_dung": "tin mới, lịch, nhắc việc"},
    "lat_trang": {"ham": lat_trang, "mo_ta": "lật trang giấy", "khi_dung": "sang mục mới, văn bản, báo chí"},
    "bung_tay": {"ham": bung_tay, "mo_ta": "búng tay", "khi_dung": "đổi cảnh nhanh, hiện đáp án"},
    "tich_tac": {"ham": tich_tac, "mo_ta": "đồng hồ tích-tắc", "khi_dung": "đếm ngược, hạn chót"},
    "sai": {"ham": sai, "mo_ta": "báo sai (buzz hai lần)", "khi_dung": "sai, lừa đảo, điều cần tránh"},
}


def tao(ten: str, **kw) -> list[float]:
    """Tao tieng theo ten trong DANH_MUC (KeyError neu khong co)."""
    return DANH_MUC[ten]["ham"](**kw)
