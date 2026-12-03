"""scripts/lay_thoi_tiet.py: doi ma thoi tiet + dung props cho mau ThoiTiet, khong can mang."""
import importlib.util
import unittest
from datetime import datetime
from pathlib import Path

_P = Path(__file__).resolve().parent.parent / "scripts" / "lay_thoi_tiet.py"
_spec = importlib.util.spec_from_file_location("lay_thoi_tiet", _P)
ltt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ltt)

MAU = {
    "daily": {
        "time": ["2026-11-21", "2026-11-22", "2026-11-23"],
        "weather_code": [0, 81, 77],
        "temperature_2m_max": [31.7, 31.8, 32.0],
        "temperature_2m_min": [24.7, 24.8, 25.5],
        "precipitation_probability_max": [24, 57, None],
        "wind_speed_10m_max": [12.3, 15.6, 9.4],
    }
}


class TestLayThoiTiet(unittest.TestCase):
    def setUp(self):
        self.p = ltt.thanh_props(MAU, "An Thạnh Thủy", datetime(2026, 11, 21, 18, 5))

    def test_doi_ma_quen_va_ma_la(self):
        self.assertEqual(ltt.doi_ma(81), ("Mưa rào", "mua"))
        self.assertEqual(ltt.doi_ma(95)[1], "dong")
        self.assertEqual(ltt.doi_ma(77), ("Nhiều mây", "may"))  # ma la: khong bia chu

    def test_ba_ngay_dung_so_lieu(self):
        n = self.p["ngay"]
        self.assertEqual(len(n), 3)
        self.assertEqual(n[0]["nhan"], "Hôm nay")
        self.assertEqual(n[1]["nhan"], "Chủ Nhật 22/11")
        self.assertEqual((n[1]["troi"], n[1]["cao"], n[1]["thap"], n[1]["mua"], n[1]["gio"]),
                         ("Mưa rào", 32, 25, 57, 16))
        self.assertEqual(n[2]["mua"], 0)  # thieu xac suat mua -> 0

    def test_luon_ghi_nguon_va_gio(self):
        self.assertIn("Open-Meteo", self.p["nguon"])
        self.assertIn("18:05 ngày 21/11/2026", self.p["nguon"])

    def test_bieu_tuong_mau_ve_duoc(self):
        hop_le = {"nang", "may-nang", "may", "mua", "dong", "suong"}
        self.assertTrue({b for _, b in ltt.MA_WMO.values()} <= hop_le)


if __name__ == "__main__":
    unittest.main()
