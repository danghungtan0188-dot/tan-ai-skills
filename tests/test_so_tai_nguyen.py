"""So tai nguyen chung: file khop repo, moi muc co nguon that + giay phep, tim duoc bang tieng Viet co/khong dau."""

import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "tai-nguyen"))

import so_tai_nguyen as st  # noqa: E402

SO = st.dung()


class SoTaiNguyen(unittest.TestCase):
    def test_file_khop_repo(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(st.main(["--kiem"]), 0, "tai-nguyen.json cu hoac thieu nguon/giay phep: chay --dung")

    def test_du_8_nhom_va_dem_dung(self):
        so = json.loads(st.RA.read_text(encoding="utf-8"))
        self.assertEqual(list(so["nhom"]), list(st.NHOM))
        self.assertEqual(len(st.NHOM), 8)
        for k, n in so["dem"].items():
            self.assertEqual(n, sum(x["nhom"] == k for x in so["tai_nguyen"]))
            self.assertGreater(n, 0, f"nhom {k} rong")

    def test_moi_muc_du_truong_va_nguon_ton_tai(self):
        ids = [x["id"] for x in SO["tai_nguyen"]]
        self.assertEqual(len(ids), len(set(ids)))
        for x in SO["tai_nguyen"]:
            with self.subTest(id=x["id"]):
                for k in ("id", "nhom", "loai", "ten", "mo_ta", "the", "nguon", "giay_phep", "lenh"):
                    self.assertTrue(x[k], f"thieu {k}")
                self.assertTrue((GOC / x["nguon"]).exists(), x["nguon"])
                self.assertTrue(x["xem"] is None or (GOC / x["xem"]).exists())

    def test_so_khop_du_lieu_goc(self):
        def dem(nhom, loai):
            return sum(x["nhom"] == nhom and x["loai"].startswith(loai) for x in SO["tai_nguyen"])
        kieu = json.loads((st.MG / "assets/bo-chu/kieu.json").read_text(encoding="utf-8"))["kieu"]
        self.assertEqual(dem("chu", "bo-chu") + dem("chu", "chu-kem-vat"), len(kieu))
        self.assertEqual(dem("chuyen-canh", "xfade-"), 27)
        ct = json.loads((GOC / "tai-nguyen/lut/cong-thuc.json").read_text(encoding="utf-8"))
        self.assertEqual(dem("loc-mau", "lut"), sum(not k.startswith("_") for k in ct))

    def test_tim_co_dau_khong_dau_va_khong_khop_mau_chu(self):
        a = [x["id"] for x in st.tim(SO, "đồng hồ", None)]
        b = [x["id"] for x in st.tim(SO, "dong ho", None)]
        self.assertEqual(a, b)
        self.assertIn("sticker/vat-dong/dong-ho", a)
        self.assertFalse(any("phong-su" in i for i in a), "'ho' khong duoc khop 'phong'")
        am = [x["id"] for x in st.tim(SO, "ấm", "loc-mau")]
        self.assertEqual(am[0], "loc-mau/lut/am", "ten trung tu khoa phai len dau")
        self.assertIn("loc-mau/ffmpeg/warm", am)
        self.assertEqual(st.tim(SO, "khongcotunay", None), [])


if __name__ == "__main__":
    unittest.main()
