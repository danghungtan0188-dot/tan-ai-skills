#!/usr/bin/env python3
"""Lấy dự báo thời tiết 3 ngày từ Open-Meteo → file props JSON cho mẫu đồ hoạ `ThoiTiet` (do-hoa/).

  python scripts/lay_thoi_tiet.py [--noi "An Thạnh Thủy"] [--vi-do 10.39 --kinh-do 106.47] [--ra thoi-tiet.json]
  python -m tan_studio do-hoa thoi-tiet --props thoi-tiet.json --out ThoiTiet.mp4

Dữ liệu là DỰ BÁO của mô hình (không phải thời gian thực): file ghi rõ nguồn + giờ lấy, mẫu in dòng đó lên hình.
Open-Meteo miễn phí cho việc phi thương mại, không cần khoá API. Bản tin có thu tiền → phải đổi gói/nguồn.
Exit 0 = đã ghi file; 2 = lỗi mạng / dữ liệu.
"""

import argparse
import json
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

API = "https://api.open-meteo.com/v1/forecast"
NGAY_LAY = 3
THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]

# Mã thời tiết WMO (Open-Meteo dùng) → (chữ tiếng Việt, biểu tượng mẫu vẽ: nang | may-nang | may | mua | dong | suong)
MA_WMO = {
    0: ("Trời nắng", "nang"),
    1: ("Nắng, ít mây", "may-nang"),
    2: ("Có mây, nắng gián đoạn", "may-nang"),
    3: ("Nhiều mây", "may"),
    45: ("Sương mù", "suong"),
    48: ("Sương mù", "suong"),
    51: ("Mưa phùn nhẹ", "mua"),
    53: ("Mưa phùn", "mua"),
    55: ("Mưa phùn dày", "mua"),
    61: ("Mưa nhỏ", "mua"),
    63: ("Mưa vừa", "mua"),
    65: ("Mưa to", "mua"),
    80: ("Mưa rào nhẹ", "mua"),
    81: ("Mưa rào", "mua"),
    82: ("Mưa rào rất to", "mua"),
    95: ("Có dông", "dong"),
    96: ("Dông kèm mưa đá", "dong"),
    99: ("Dông kèm mưa đá", "dong"),
}


def doi_ma(ma: int) -> tuple[str, str]:
    """Mã lạ (tuyết, mưa băng… gần như không có ở Nam Bộ) → coi là nhiều mây, không bịa chữ."""
    return MA_WMO.get(int(ma), ("Nhiều mây", "may"))


def nhan_ngay(ngay: str, hom_nay: date) -> str:
    d = date.fromisoformat(ngay)
    if d == hom_nay:
        return "Hôm nay"
    return f"{THU[d.weekday()]} {d.day:02d}/{d.month:02d}"


def thanh_props(du_lieu: dict, noi: str, luc: datetime) -> dict:
    """JSON Open-Meteo (mục daily) → props mẫu ThoiTiet. Tách riêng để test không cần mạng."""
    d = du_lieu["daily"]
    ngay = []
    for i, iso in enumerate(d["time"][:NGAY_LAY]):
        chu, bieu_tuong = doi_ma(d["weather_code"][i])
        ngay.append({
            "nhan": nhan_ngay(iso, luc.date()),
            "troi": chu,
            "bieuTuong": bieu_tuong,
            "cao": round(d["temperature_2m_max"][i]),
            "thap": round(d["temperature_2m_min"][i]),
            "mua": int(d["precipitation_probability_max"][i] or 0),
            "gio": round(d["wind_speed_10m_max"][i]),
        })
    if not ngay:
        raise ValueError("Open-Meteo không trả ngày nào")
    return {
        "tiLe": "16:9",
        "thoiLuong": 15,
        "noi": noi,
        "ngay": ngay,
        "nguon": f"Nguồn: Open-Meteo (dự báo mô hình) · cập nhật {luc:%H:%M} ngày {luc:%d/%m/%Y}",
    }


def lay(vi_do: float, kinh_do: float) -> dict:
    q = urllib.parse.urlencode({
        "latitude": vi_do,
        "longitude": kinh_do,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_speed_10m_max",
        "timezone": "Asia/Bangkok",  # GMT+7, cùng giờ Việt Nam
        "forecast_days": NGAY_LAY,
    })
    with urllib.request.urlopen(f"{API}?{q}", timeout=30) as r:
        return json.load(r)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--noi", default="An Thạnh Thủy", help="tên địa phương in lên hình")
    ap.add_argument("--vi-do", type=float, default=10.39)
    ap.add_argument("--kinh-do", type=float, default=106.47)
    ap.add_argument("--ti-le", default="16:9", choices=["16:9", "9:16"])
    ap.add_argument("--ra", default="thoi-tiet.json")
    a = ap.parse_args()
    try:
        props = thanh_props(lay(a.vi_do, a.kinh_do), a.noi, datetime.now())
    except (OSError, ValueError, KeyError, IndexError, TypeError) as e:
        print(f"Không lấy được dự báo: {e}", file=sys.stderr)
        return 2
    props["tiLe"] = a.ti_le
    Path(a.ra).write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")
    for n in props["ngay"]:
        print(f"{n['nhan']:>16}: {n['troi']}, {n['thap']}–{n['cao']}°C, mưa {n['mua']}%, gió {n['gio']} km/h")
    print(f"Đã ghi {a.ra}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
