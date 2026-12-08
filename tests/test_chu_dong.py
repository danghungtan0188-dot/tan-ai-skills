"""Chu dong vao / ra / lap (motion-graphics-tan/assets/chu-dong + scripts/render_chu_dong.py): du 24 kieu, Python va JS
cung danh sach, moi kieu co tieng (hoac im co chu y), chay kho khong ghi, khong tween filter, trang xem truoc du kieu."""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "skills" / "motion-graphics-tan" / "scripts"
GOC = REPO / "skills" / "motion-graphics-tan" / "assets" / "chu-dong"
sys.path.insert(0, str(SCRIPTS))

import render_chu_dong as rcd  # noqa: E402


class TestKieu(unittest.TestCase):
    def test_du_24_kieu(self):
        k = rcd.KIEU
        self.assertEqual((len(k["VAO"]), len(k["RA"]), len([x for x in k["LAP"] if x != "khong"])), (10, 8, 6))
        self.assertIn("khong", k["LAP"])

    def test_ten_khong_trung(self):
        tat_ca = rcd.KIEU["VAO"] + rcd.KIEU["RA"] + rcd.KIEU["LAP"]
        self.assertEqual(len(tat_ca), len(set(tat_ca)))

    def test_moi_kieu_vao_ra_co_khai_bao_tieng(self):
        self.assertEqual(set(rcd.TIENG_VAO), set(rcd.KIEU["VAO"]))
        self.assertEqual(set(rcd.TIENG_RA), set(rcd.KIEU["RA"]))
        import tieng_them
        biet = {"whoosh", "whoosh-nhe", "whoosh-nhanh", "whoosh-ra", "pop", "dap", "typing", "xoa"} | set(tieng_them.DANH_MUC)
        for t in list(rcd.TIENG_VAO.values()) + list(rcd.TIENG_RA.values()):
            self.assertTrue(t is None or t in biet, t)

    def test_ra_dai_co_cho_moi_kieu_ra(self):
        for r in rcd.KIEU["RA"]:
            self.assertTrue(0 < rcd.ra_dai(r, 12) <= 0.9, r)

    def test_khong_tween_filter(self):
        js = (GOC / "chu-dong.js").read_text(encoding="utf-8")
        self.assertNotRegex(js, r"filter\s*:")

    def test_vung_cat_khong_cat_dau_tieng_viet(self):
        """clip-path phai de cho dau (Ủ, Ạ) nho ra tren/duoi dong: le tren < 0 (hoac 100% luc an), le duoi < 0."""
        js = (GOC / "chu-dong.js").read_text(encoding="utf-8")
        vung = re.findall(r"inset\(([^)]*)\)", js)
        self.assertTrue(vung)
        for v in vung:
            tren, _, duoi, _ = [float(x.rstrip("%")) for x in v.split()]
            self.assertTrue(tren < 0 or tren == 100, v)
            self.assertLess(duoi, 0, v)

    def test_ke_am_tat_dinh_va_trong_phim(self):
        for v in rcd.KIEU["VAO"]:
            for r in rcd.KIEU["RA"]:
                a = rcd.ke_am("AN THẠNH THỦY", v, r, 3.0)
                self.assertEqual(a, rcd.ke_am("AN THẠNH THỦY", v, r, 3.0))
                self.assertTrue(all(0 <= t < 3.0 for t, _ in a), (v, r, a))


class TestHtml(unittest.TestCase):
    def test_chen_thu_vien_va_font(self):
        h = rcd.dung_html(3, False, True)
        self.assertNotIn("/*CHU_DONG*/", h)
        self.assertNotIn("/*FONTS*/", h)
        self.assertIn("const CHU_DONG", h)
        self.assertIn("--nen: transparent", h)
        self.assertIn('data-duration="3"', h)

    def test_khung_doc(self):
        h = rcd.dung_html(4, True, False)
        self.assertIn('data-width="1080" data-height="1920"', h)
        self.assertIn('data-resolution="portrait"', h)

    def test_qua_ngan_bi_tu_choi(self):
        with self.assertRaises(SystemExit):
            rcd.dung_html(1.0, False, True)


class TestLenh(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def chay(self, *a):
        return subprocess.run([sys.executable, str(SCRIPTS / "render_chu_dong.py"), *a], capture_output=True, text=True,
                              encoding="utf-8", check=False)

    def test_xem_khong_ghi(self):
        r = self.chay("--vao", "go-chu", "--ra", "tan-chu", "--lap", "song", "--ra-thu", str(self.tmp / "ra"), "--xem")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("typing", r.stdout)
        self.assertFalse((self.tmp / "ra").exists())

    def test_kieu_sai(self):
        self.assertEqual(self.chay("--vao", "khong-co", "--xem").returncode, 2)
        self.assertEqual(self.chay("--font", "Arial", "--xem").returncode, 2)

    def test_trang_xem_truoc(self):
        r = self.chay("--trang", str(self.tmp / "t"))
        self.assertEqual(r.returncode, 0, r.stderr)
        h = (self.tmp / "t" / "xem-truoc.html").read_text(encoding="utf-8")
        self.assertIn("const CHU_DONG", h)
        self.assertTrue((self.tmp / "t" / "assets" / "fonts" / "anton-vietnamese.woff2").exists())


if __name__ == "__main__":
    unittest.main()
